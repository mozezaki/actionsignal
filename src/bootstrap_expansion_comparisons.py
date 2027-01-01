"""Paired family uncertainty for fixed development predictions, without new inference."""
import hashlib
import argparse
import json
from pathlib import Path
from paired_bootstrap import paired_family_bootstrap

ROOT=Path(__file__).resolve().parents[1]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--expanded-count',type=int,choices=[156,1200],default=156)
    count=parser.parse_args().expanded_count
    source=ROOT/'data/private/development36_adjudicated_v1.jsonl';raw=source.read_bytes()
    digest=hashlib.sha256(raw).hexdigest()
    if digest!='93ea0b1c520166b971d73f617d02a33440b29f955df34ec3a84a4bb069efa118':raise ValueError('Unexpected development snapshot')
    data=[json.loads(s) for s in raw.decode('utf-8').splitlines()];ids=[r['id'] for r in data]
    truth=[r['label'] for r in data];families=[r['template_group'] for r in data]
    cache={};hashes={}
    for size in [30,count]:
        for arm in ['general','targeted']:
            for seed in [42,123,2026]:
                key=f'gliclass_reviewed{size}_{arm}_seed{seed}';folder=ROOT/f'runs/private/{key}'
                manifest=json.loads((folder/'manifest.json').read_text())
                if manifest['dev_sha256']!=digest:raise ValueError('Development mismatch')
                p=folder/'finetuned_predictions.jsonl';rows=[json.loads(s) for s in p.read_text().splitlines()]
                by_id={r['id']:r for r in rows}
                if len(rows)!=len(ids) or set(by_id)!=set(ids):raise ValueError('Predictions not aligned')
                if [by_id[i]['true_label'] for i in ids]!=truth:raise ValueError('Gold mismatch')
                cache[key]=[by_id[i]['predicted_label'] for i in ids];hashes[key]=hashlib.sha256(p.read_bytes()).hexdigest()
    results=[]
    for seed in [42,123,2026]:
        pairs=[(f'expanded_minus_pilot_{arm}',f'gliclass_reviewed30_{arm}_seed{seed}',f'gliclass_reviewed{count}_{arm}_seed{seed}') for arm in ['general','targeted']]
        pairs.append(('expanded_targeted_minus_general',f'gliclass_reviewed{count}_general_seed{seed}',f'gliclass_reviewed{count}_targeted_seed{seed}'))
        for name,left,right in pairs:
            results.append(dict(comparison=name,training_seed=seed,**paired_family_bootstrap(truth,cache[left],cache[right],families,draws=5000,seed=42)))
    report=dict(stage='posthoc_historical_development_uncertainty',final_test=False,development_sha256=digest,
        expanded_training_rows_per_arm=count,
        prediction_sha256=hashes,comparisons=results,runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        limitations=['Nine descriptive intervals; no multiplicity-adjusted inference or confirmatory significance claim.',
            'Existing template_group fields are provisional families, not independently adjudicated source groups.',
            'Per-seed intervals condition on a fixed trained model; do not combine rows across seeds as independent observations.',
            'Repeated development reuse and posthoc comparison choice prevent an independent final-test interpretation.',
            'Training size, update count and content mix changed together.'])
    filename='expansion_family_bootstrap.json' if count==156 else 'expansion1200_family_bootstrap.json'
    (ROOT/'results'/filename).write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(results,indent=2))


if __name__=='__main__':main()
