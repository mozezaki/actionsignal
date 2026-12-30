"""Fixed timestamp-masking ablation on historical development, all three targeted seeds."""
import gc
import hashlib
import json
from pathlib import Path
from train_gliclass import ROOT, LABELS, DESCRIPTIONS, load_checked, model_input


def masked_row(row):
    return dict(row, received_at=None)


def main():
    out=ROOT/'runs/private/gliclass_reviewed30_receipt_ablation_v1'
    if out.exists():raise FileExistsError('Preserve prior ablation')
    train_path=ROOT/'data/synthetic/final_assistant_reviewed_v1/targeted.jsonl'
    dev_path=ROOT/'data/private/development36_adjudicated_v1.jsonl'
    _,rows=load_checked(train_path,dev_path,True)
    import torch
    from transformers import AutoTokenizer
    from gliclass import GLiClassModel
    from gliclass.data_processing import GLiClassDataset, DataCollatorWithPadding, AugmentationConfig
    from sklearn.metrics import classification_report, confusion_matrix, f1_score
    if not torch.cuda.is_available():raise RuntimeError('CUDA required')
    torch.backends.cuda.enable_cudnn_sdp(False)
    out.mkdir(parents=True)
    reports=[]
    for seed in (42,123,2026):
        source=ROOT/f'runs/private/gliclass_reviewed30_targeted_seed{seed}'
        manifest=json.loads((source/'manifest.json').read_text())
        if (manifest['dev_sha256']!=hashlib.sha256(dev_path.read_bytes()).hexdigest()
                or manifest['train_sha256']!=hashlib.sha256(train_path.read_bytes()).hexdigest()):
            raise ValueError('Source data changed')
        model=GLiClassModel.from_pretrained(source/'checkpoint',use_kernels=False).to(device='cuda',dtype=torch.float32)
        tokenizer=AutoTokenizer.from_pretrained(source/'checkpoint')
        model.config.problem_type='single_label_classification';model.model.num_labels=3;model.eval()
        collator=DataCollatorWithPadding(device='cuda')
        predictions={}
        for condition in ('receipt_present','receipt_hidden'):
            input_rows=rows if condition=='receipt_present' else [masked_row(r) for r in rows]
            records=[dict(text=model_input(r),all_labels=list(DESCRIPTIONS),true_labels=[DESCRIPTIONS[LABELS.index(r['label'])]]) for r in input_rows]
            ds=GLiClassDataset(records,tokenizer,AugmentationConfig(enabled=False),max_length=384,
                              problem_type='single_label_classification',architecture_type=model.config.architecture_type,
                              prompt_first=model.config.prompt_first,shuffle_labels=False)
            pred=[]
            with torch.inference_mode():
                for i,row in enumerate(rows):
                    batch={k:v.to('cuda') if isinstance(v,torch.Tensor) else v for k,v in collator([ds[i]]).items()}
                    with torch.autocast('cuda',dtype=torch.bfloat16):logits=model(**batch).logits.float()
                    if logits.shape!=(1,3) or not torch.isfinite(logits).all():raise RuntimeError('Invalid logits')
                    pred.append(dict(id=row['id'],true_label=row['label'],predicted_label=LABELS[int(logits.argmax(-1).item())]))
            predictions[condition]=pred
            (out/f'seed{seed}_{condition}.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in pred),encoding='utf-8')
        original=[json.loads(s) for s in (source/'finetuned_predictions.jsonl').read_text().splitlines() if s.strip()]
        if [(r['id'],r['predicted_label']) for r in original]!=[(r['id'],r['predicted_label']) for r in predictions['receipt_present']]:
            raise RuntimeError('Control predictions do not reproduce the original checkpoint evaluation')
        stats={}
        for condition,pred in predictions.items():
            y=[r['true_label'] for r in pred];p=[r['predicted_label'] for r in pred]
            stats[condition]=dict(macro_f1=f1_score(y,p,labels=LABELS,average='macro',zero_division=0),
                                  per_class=classification_report(y,p,labels=LABELS,output_dict=True,zero_division=0),
                                  confusion_matrix=confusion_matrix(y,p,labels=LABELS).tolist())
        changed=sum(a['predicted_label']!=b['predicted_label'] for a,b in zip(predictions['receipt_present'],predictions['receipt_hidden']))
        report=dict(seed=seed,source_manifest_sha256=hashlib.sha256((source/'manifest.json').read_bytes()).hexdigest(),
                    control_reproduced=True,changed_predictions=changed,conditions=stats,
                    hidden_minus_present_macro_f1=stats['receipt_hidden']['macro_f1']-stats['receipt_present']['macro_f1'])
        reports.append(report)
        print(json.dumps({'seed':seed,'changed':changed,'delta':report['hidden_minus_present_macro_f1']}),flush=True)
        del model,ds,collator;gc.collect();torch.cuda.empty_cache()
    result=dict(stage='historical_development_receipt_masking',final_test=False,arm='targeted',rows=len(rows),
                rows_with_receipt=sum(bool(r.get('received_at')) for r in rows),label_order=LABELS,
                manipulation='Replace received_at with None, rendered as Received: unknown; all other fields and labels fixed.',
                dev_sha256=hashlib.sha256(dev_path.read_bytes()).hexdigest(),
                runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),runs=reports,
                limitations=['Small repeatedly seen development set, not a deadline-dependent diagnostic benchmark.',
                             'Masking changes available information; labels deliberately remain the original gold.',
                             'Unchanged classification does not prove the model ignores time or cannot perform date reasoning.',
                             'No retraining, prompt selection or final-test evaluation.'])
    (out/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    (ROOT/'results/receipt_masking_development_ablation.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':main()
