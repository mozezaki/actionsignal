"""Small assistant-authored synthetic diagnostic; never a natural-real test score."""
import argparse
import gc
import hashlib
import json
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

from action_policy import decide
from train_gliclass import ROOT, LABELS, DESCRIPTIONS, model_input
from audit_new_synthetic_inventory import BATCHES

SCENARIOS = [
    ('audio_licence', 'en', 'Museum audio licence',
     'To retain permission to use the museum audio guide, you must return the signed licence by 12 January 2027 at 16:30 (UTC+02:00).',
     'Urgent reminder: the optional museum audio guide survey closes on 12 January 2027 at 16:30 (UTC+02:00). Participation is entirely optional.',
     'Your signed museum audio guide licence has been accepted. No further action is required.'),
    ('auction_form', 'en', 'Cactus auction paperwork',
     'Your cactus auction entry requires a completed ownership form. Submit it by 12 January 2027 at 16:30 (UTC+02:00) to keep your entry valid.',
     'Urgent: an optional cactus auction feedback form closes on 12 January 2027 at 16:30 (UTC+02:00). You can skip it without affecting your entry.',
     'The ownership form for your cactus auction entry is complete and accepted. You do not need to send anything else.'),
    ('observatory_roster', 'he', 'רשימת משתתפים במצפה',
     'כדי לשמור את המקום של הקבוצה במצפה הכוכבים, חובה לשלוח את רשימת המשתתפים עד 12 בינואר 2027 בשעה 16:30 (UTC+02:00).',
     'דחוף: הסקר על הביקור במצפה הכוכבים נסגר ב-12 בינואר 2027 בשעה 16:30 (UTC+02:00). ההשתתפות בסקר היא רשות ואינה משפיעה על ההזמנה.',
     'רשימת המשתתפים של הקבוצה במצפה הכוכבים התקבלה ואושרה. אין צורך בפעולה נוספת.'),
    ('mosaic_catalogue', 'he', 'קטלוג תערוכת פסיפס',
     'לצורך הכללת היצירה שלך בקטלוג תערוכת הפסיפס, נדרש אישור בכתב לנוסח התיאור. יש לשלוח את האישור עד 12 בינואר 2027 בשעה 16:30 (UTC+02:00).',
     'דחוף: אפשר לענות על שאלון רשות בנוגע לקטלוג תערוכת הפסיפס עד 12 בינואר 2027 בשעה 16:30 (UTC+02:00). אי מילוי השאלון לא ישפיע על הכללת היצירה.',
     'האישור שלך לנוסח התיאור בקטלוג תערוכת הפסיפס התקבל. התהליך הסתיים ואין צורך בפעולה נוספת.'),
]
VARIANTS = [('49h', 49, 'required'), ('48h', 48, 'required'), ('47h', 47, 'required'),
            ('missing_receipt', None, 'required'), ('optional_decoy', 1, 'optional'), ('resolved', 1, 'resolved')]


def build_rows():
    deadline = datetime.fromisoformat('2027-01-12T16:30:00+02:00')
    rows = []
    for family, language, subject, required, optional, resolved in SCENARIOS:
        for variant, hours, action in VARIANTS:
            receipt = (deadline-timedelta(hours=hours)).isoformat() if hours is not None else None
            facts = dict(action_status=action, received_at=receipt, deadline_at=deadline.isoformat())
            rows.append(dict(id=f'temporal_v1_{family}_{variant}', template_group=f'temporal_v1_{family}',
                variant=variant, language=language, subject=subject,
                text={'required':required, 'optional':optional, 'resolved':resolved}[action],
                received_at=receipt, label=decide(facts), authored_facts=facts,
                source_type='synthetic', annotation_status='ai_authored_diagnostic', reviewer_type='ai',
                human_approved=False, training_eligible=False, generation_eligible=False,
                split='synthetic_diagnostic_development'))
    return rows


def contrast_metrics(rows, predictions):
    if len(rows) != len(predictions) or any(p not in LABELS+['invalid'] for p in predictions):
        raise ValueError('One valid prediction required per diagnostic row')
    grouped = {}
    for row, pred in zip(rows, predictions):
        grouped.setdefault(row['template_group'], {})[row['variant']] = (row['label'], pred)
    correct = lambda values: all(gold == pred for gold, pred in values)
    return dict(groups=len(grouped), all_six_correct=sum(correct(g.values()) for g in grouped.values()),
        boundary_triplets_correct=sum(correct(g[v] for v in ['49h','48h','47h']) for g in grouped.values()),
        expected_49_to_48_transition_correct=sum(g['49h'][1]=='non_urgent' and g['48h'][1]=='urgent' for g in grouped.values()),
        missing_receipt_correct=sum(g['missing_receipt'][1]=='unclear' for g in grouped.values()),
        optional_urgency_decoy_correct=sum(g['optional_decoy'][1]=='non_urgent' for g in grouped.values()),
        resolved_correct=sum(g['resolved'][1]=='non_urgent' for g in grouped.values()))


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--build-only',action='store_true')
    parser.add_argument('--training-count',type=int,choices=[30,156,1200],default=30)
    args=parser.parse_args()
    rows=build_rows()
    path=ROOT/'data/diagnostics/temporal_v1.jsonl'
    raw=''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows).encode('utf-8')
    if path.exists() and path.read_bytes()!=raw:raise ValueError('Frozen diagnostic differs; use a new version')
    prior=[]
    for name in BATCHES:
        prior.extend(json.loads(s) for s in (ROOT/f'data/synthetic/{name}/reviewed.jsonl').read_text(encoding='utf-8').splitlines())
    bodies={' '.join(r['text'].casefold().split()) for r in prior}
    if any(' '.join(r['text'].casefold().split()) in bodies for r in rows):raise ValueError('Training body overlap')
    path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
    if args.build_only:
        print(json.dumps(dict(rows=len(rows),groups=4,labels=dict(Counter(r['label'] for r in rows)),sha256=hashlib.sha256(raw).hexdigest())));return
    run_name='temporal_v1' if args.training_count==30 else f'temporal_v1_{args.training_count}'
    out=ROOT/f'runs/diagnostics/{run_name}'
    if out.exists():raise FileExistsError('Preserve first diagnostic run')
    import torch
    from transformers import AutoTokenizer
    from gliclass import GLiClassModel
    from gliclass.data_processing import GLiClassDataset, DataCollatorWithPadding, AugmentationConfig
    from sklearn.metrics import classification_report, confusion_matrix, f1_score
    if not torch.cuda.is_available():raise RuntimeError('CUDA required')
    torch.backends.cuda.enable_cudnn_sdp(False);out.mkdir(parents=True)
    reports=[]
    for arm in ['general','targeted']:
        for seed in [42,123,2026]:
            source=ROOT/f'runs/private/gliclass_reviewed{args.training_count}_{arm}_seed{seed}'
            source_manifest=json.loads((source/'manifest.json').read_text())
            if source_manifest['train_rows']!=args.training_count or source_manifest['seed']!=seed:
                raise ValueError('Unexpected checkpoint metadata')
            model=GLiClassModel.from_pretrained(source/'checkpoint',use_kernels=False).to(device='cuda',dtype=torch.float32)
            tokenizer=AutoTokenizer.from_pretrained(source/'checkpoint')
            model.config.problem_type='single_label_classification';model.model.num_labels=3;model.eval()
            collator=DataCollatorWithPadding(device='cuda')
            records=[dict(text=model_input(r),all_labels=list(DESCRIPTIONS),true_labels=[DESCRIPTIONS[LABELS.index(r['label'])]]) for r in rows]
            ds=GLiClassDataset(records,tokenizer,AugmentationConfig(enabled=False),max_length=384,
                problem_type='single_label_classification',architecture_type=model.config.architecture_type,
                prompt_first=model.config.prompt_first,shuffle_labels=False)
            pred=[]
            with torch.inference_mode():
                for i in range(len(rows)):
                    batch={k:v.to('cuda') if isinstance(v,torch.Tensor) else v for k,v in collator([ds[i]]).items()}
                    with torch.autocast('cuda',dtype=torch.bfloat16):logits=model(**batch).logits.float()
                    if logits.shape!=(1,3) or not torch.isfinite(logits).all():raise RuntimeError('Invalid logits')
                    pred.append(LABELS[int(logits.argmax(-1).item())])
            y=[r['label'] for r in rows]
            predictions=[dict(id=r['id'],true_label=r['label'],predicted_label=p) for r,p in zip(rows,pred)]
            (out/f'{arm}_seed{seed}.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in predictions))
            report=dict(arm=arm,seed=seed,macro_f1=f1_score(y,pred,labels=LABELS,average='macro',zero_division=0),
                contrasts=contrast_metrics(rows,pred),per_class=classification_report(y,pred,labels=LABELS,output_dict=True,zero_division=0),
                confusion_matrix=confusion_matrix(y,pred,labels=LABELS).tolist(),
                source_manifest_sha256=hashlib.sha256((source/'manifest.json').read_bytes()).hexdigest())
            reports.append(report);print(json.dumps(dict(arm=arm,seed=seed,contrasts=report['contrasts'])),flush=True)
            del model,ds,collator;gc.collect();torch.cuda.empty_cache()
    result=dict(stage='assistant_authored_synthetic_diagnostic',final_test=False,rows=24,groups=4,label_order=LABELS,
        dataset_sha256=hashlib.sha256(raw).hexdigest(),runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),runs=reports,
        training_rows_per_model=args.training_count,training_body_overlap=0,
        limitations=['Only four assistant-authored situations; non-blind policy-derived labels, not human gold.',
            'Diagnostic authored after observing development weaknesses; not preregistered final evaluation.',
            'Required-message bodies deliberately repeat across receipt variants; rows are not independent.',
            'No natural-real accuracy claim; no tuning or retraining in this run.',
            'Exact body screening does not establish absence of related semantic templates.',
            'Known cutoff and explicit timezone simplify the task; policy agreement is not independent validation.'])
    (out/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    (ROOT/f'results/{run_name}.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':main()
