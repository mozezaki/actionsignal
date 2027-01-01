"""Freeze an exploratory AI-reference comparison; never promote AI labels to gold."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
LABELS=['urgent','non_urgent','unclear']
SEEDS=[42,123,2026]


def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):return [json.loads(s) for s in path.read_text(encoding='utf-8').splitlines() if s.strip()]


def select_references(rows,assignments):
    if len({r['id'] for r in rows})!=len(rows):raise ValueError('Duplicate inventory IDs')
    if len({r['id'] for r in assignments})!=len(assignments):raise ValueError('Duplicate group assignments')
    groups={r['id']:r for r in assignments}
    if set(groups)!={r['id'] for r in rows}:raise ValueError('Incomplete or mismatched group audit')
    selected=[]
    for row in rows:
        if row['label_origin']!='assistant_full_text_review' or groups[row['id']]['reserved_overlap_hold']:continue
        if not row.get('assistant_semantic_review') or not row.get('development_exposed'):
            raise ValueError('Selected row lacks explicit review/exposure provenance')
        if row.get('split')!='development_only' or row.get('label') not in LABELS:
            raise ValueError('Only development-only labeled rows are eligible')
        if any(row.get(k) for k in ['human_approved','independent_human_gold','training_eligible','final_test_eligible','generation_input_allowed']):
            raise ValueError('Unexpected approval flags; preserve distinct annotation cohorts')
        selected.append(dict(row,comparison_group=groups[row['id']]['split_group'],
            evaluation_purpose='exploratory_ai_reference_agreement',independent_test=False))
    if set(r['label'] for r in selected)!=set(LABELS):raise ValueError('All three classes are required')
    if len({' '.join(r['text'].casefold().split()) for r in selected})!=len(selected):raise ValueError('Duplicate selected text')
    return sorted(selected,key=lambda r:r['id'])


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--inventory',type=Path,required=True)
    parser.add_argument('--groups',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    public=ROOT/'results/expanded_ai_agreement_plan.json'
    if args.out.exists() or public.exists():raise FileExistsError('Preserve the frozen plan')
    follow=json.loads((ROOT/'results/real_inventory_review_followup_002.json').read_text())
    audit=json.loads((args.groups/'summary.json').read_text())
    if digest(args.inventory)!=follow['updated_inventory_sha256'] or audit['input_sha256']!=digest(args.inventory):
        raise ValueError('Inventory/group lineage mismatch')
    rows=load(args.inventory);assignments=load(args.groups/'assignments.jsonl')
    selected=select_references(rows,assignments)
    legacy=json.loads((ROOT/'results/matched1200_experiment_plan.json').read_text())
    bundle=ROOT/'data/synthetic/matched2400_v1'
    checkpoints=[]
    for arm in ['general','targeted']:
        train_path=bundle/(arm+'.jsonl');train=load(train_path)
        if digest(train_path)!=legacy['arm_sha256'][arm] or len(train)!=1200:raise ValueError('Frozen training changed')
        if any(r.get('source_type')!='synthetic' or r.get('human_approved') or not r.get('training_eligible') for r in train):
            raise ValueError('Frozen synthetic training provenance changed')
        if {r['id'] for r in train}&{r['id'] for r in selected}:raise ValueError('Train/reference ID overlap')
        if {' '.join(r['text'].casefold().split()) for r in train}&{' '.join(r['text'].casefold().split()) for r in selected}:
            raise ValueError('Train/reference exact-text overlap')
        for seed in SEEDS:
            folder=ROOT/f'runs/private/gliclass_reviewed1200_{arm}_seed{seed}'
            manifest=json.loads((folder/'manifest.json').read_text())
            metrics=json.loads((folder/'metrics.json').read_text())
            if manifest['train_sha256']!=digest(train_path) or manifest['seed']!=seed or not metrics['checkpoint_reload_verified']:
                raise ValueError('Checkpoint provenance mismatch')
            files=sorted(p for p in (folder/'checkpoint').rglob('*') if p.is_file())
            if not files or not any(p.suffix=='.safetensors' for p in files):raise ValueError('Missing saved weights')
            checkpoints.append(dict(arm=arm,seed=seed,model=manifest['model'],revision=manifest['revision'],
                source_manifest_sha256=digest(folder/'manifest.json'),
                files={str(p.relative_to(folder/'checkpoint')).replace('\\','/'):digest(p) for p in files}))
    args.out.mkdir(parents=True)
    target=args.out/'references.jsonl'
    target.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in selected),encoding='utf-8')
    plan=dict(stage='expanded_development_ai_reference_agreement',status='frozen_before_new_predictions',
        final_test=False,independent_human_gold=False,reference_rows=len(selected),
        reference_labels=dict(Counter(r['label'] for r in selected)),
        reference_sources=dict(Counter(r['source'] for r in selected)),
        comparison_groups=len({r['comparison_group'] for r in selected}),
        retained_assistant_rows_excluded_by_overlap=sum(r['label_origin']=='assistant_full_text_review' for r in rows)-len(selected),
        reference_sha256=digest(target),inventory_sha256=digest(args.inventory),
        group_audit_sha256=digest(args.groups/'summary.json'),group_assignments_sha256=digest(args.groups/'assignments.jsonl'),
        runner_sha256=digest(Path(__file__)),model_input_code_sha256=digest(ROOT/'src/train_gliclass.py'),
        arm_sha256=legacy['arm_sha256'],training_rows_per_arm=1200,
        label_order=LABELS,seeds=SEEDS,planned_runs=12,checkpoints=checkpoints,
        systems=['TF-IDF refit on frozen synthetic arms','Existing GLiClass final checkpoints; no retraining'],
        tfidf=dict(analyzer='char',ngram_range=[3,5],min_df=1,C=1.0,class_weight='balanced',max_iter=2000),
        gliclass=dict(max_length=384,precision='float32 weights; bfloat16 autocast',batch_size=1,
            selection='All six fixed last-epoch checkpoints from the completed development comparison'),
        timing=dict(batch_size=1,warmup_rows=5,exclude_model_loading=True,exclude_tfidf_fitting=True),
        uncertainty=dict(resamples=5000,seed=42,unit='conservative comparison_group',paired=True,percentile_interval=95),
        reporting=['Macro-F1 agreement with AI references, per-class support/precision/recall/F1 and confusion matrices.',
            'Every seed; mean/sample SD; paired targeted-minus-general differences and group-bootstrap intervals.',
            'Invalid outputs retained as failures; measured input truncation, latency and peak allocated GPU memory.',
            'No pooling with 36-row historical scores, no claim of independently verified real accuracy.'],
        scoring_runner_sha256_required_before_first_prediction=True,
        reserved_body_files_opened=False,training_or_test_flags_changed=False,
        limitations=['References are assistant AI annotations from model-screened and targeted review, not human gold.',
            'Selection is enriched and English-only by source metadata; no population prevalence or native Hebrew claim.',
            'Historical public source text may occur in model pretraining; current references are development-exposed.',
            'This is a new exploratory agreement analysis, not satisfaction of the independent final-evaluation gate.',
            'TF-IDF seeds repeat a deterministic solver; seed variability is not sampling uncertainty.',
            'Any result-informed fix requires a separately identified follow-up; no checkpoint or threshold selection on these results.'])
    for path in [args.out/'plan.json',public]:path.write_text(json.dumps(plan,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:plan[k] for k in ['stage','reference_rows','reference_labels','comparison_groups','reference_sha256','planned_runs','status']},indent=2))


if __name__=='__main__':main()
