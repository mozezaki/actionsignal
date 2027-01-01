"""Freeze the existing five accepted batches for a matched 156-per-arm experiment."""
import hashlib
import json
from collections import Counter
from pathlib import Path
from audit_new_synthetic_inventory import BATCHES
from train_gliclass import ROOT, load_checked


def main():
    out=ROOT/'data/synthetic/matched312_v1'
    if out.exists():raise FileExistsError('Preserve frozen training bundle')
    rows=[];sources=[]
    for batch in BATCHES[:5]:  # Historical five-batch experiment; never include later expansion.
        path=ROOT/f'data/synthetic/{batch}/reviewed.jsonl';raw=path.read_bytes()
        values=[json.loads(s) for s in raw.decode('utf-8').splitlines()]
        rows+=values;sources.append(dict(batch=batch,rows=len(values),sha256=hashlib.sha256(raw).hexdigest()))
    if len(rows)!=312 or len({r['id'] for r in rows})!=312:raise ValueError('Expected fixed312 distinct rows')
    for row in rows:
        if not (row['source_type']=='synthetic' and row['annotation_status']=='ai_reviewed' and row['reviewer_type']=='ai'
                and row['training_eligible'] is True and row['human_approved'] is False):raise ValueError('Wrong training status')
    if len({' '.join(r['text'].casefold().split()) for r in rows})!=312:raise ValueError('Duplicate bodies')
    arms={a:[r for r in rows if r['arm']==a] for a in ['general','targeted']}
    balance={a:{k:dict(Counter(r[k] for r in values)) for k in ['label','language','domain']} for a,values in arms.items()}
    if balance['general']!=balance['targeted'] or any(len(v)!=156 for v in arms.values()):raise ValueError('Unmatched arms')
    out.mkdir(parents=True)
    hashes={}
    for arm,values in arms.items():
        path=out/f'{arm}.jsonl';path.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in values),encoding='utf-8')
        load_checked(path,ROOT/'data/private/development36_adjudicated_v1.jsonl',True)
        hashes[arm]=hashlib.sha256(path.read_bytes()).hexdigest()
    manifest=dict(stage='frozen_existing_training_bundle_not_new_generation',rows=312,rows_per_arm=156,
        sources=sources,arm_sha256=hashes,balance=balance,human_approved=0,
        runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        development_sha256=hashlib.sha256((ROOT/'data/private/development36_adjudicated_v1.jsonl').read_bytes()).hexdigest(),
        seeds=[42,123,2026],epochs=5,selection='last_epoch_all_seeds',final_test=False,
        planned_comparisons=['Matched TF-IDF and full-weight GLiClass on historical36 development rows.',
            'Compare means to earlier30-per-arm pilot; do not choose the best seed.',
            'Temporal diagnostic remains synthetic development evidence; no final-test claims.'],
        limitations=['AI self-reviewed labels and repeatedly seen real development set.',
            '156 examples per arm remain below the1200/arm final target.',
            'Five epochs now imply160 updates versus30 previously; this is not a fixed-update learning curve.',
            'Source methods differ by batch but each method is matched between arms.',
            'No new synthetic count: this bundle duplicates existing accepted rows for reproducible training.'])
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    (ROOT/'results/matched312_training_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps(dict(rows=312,rows_per_arm=156,arm_sha256=hashes)))


if __name__=='__main__':main()
