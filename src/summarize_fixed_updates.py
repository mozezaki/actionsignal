"""Summarize all six planned update-cap runs; no private predictions published."""
import hashlib
import json
import statistics
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def main():
    plan_path=ROOT/'results/fixed30_update_plan.json'; plan=json.loads(plan_path.read_text())
    bundle=json.loads((ROOT/'data/synthetic/matched312_v1/manifest.json').read_text())
    previous=json.loads((ROOT/'results/matched156_model_comparison.json').read_text())
    pilot=json.loads((ROOT/'results/gliclass_reviewed_pilot_multiseed.json').read_text())
    runs=[]
    for seed in plan['seeds']:
        for arm in plan['arms']:
            folder=ROOT/f'runs/private/gliclass_reviewed156_updates30_{arm}_seed{seed}'
            mp=folder/'manifest.json'; rp=folder/'metrics.json'
            m=json.loads(mp.read_text()); r=json.loads(rp.read_text())
            if not (m['script_sha256']==plan['trainer_sha256'] and m['max_updates']==30 and m['seed']==seed
                    and m['train_sha256']==bundle['arm_sha256'][arm] and m['dev_sha256']==bundle['development_sha256']
                    and m['train_rows']==156 and m['dev_rows']==36 and m['checkpoint_selection']=='fixed_update_cap'
                    and r['optimizer_steps']==30 and r['training_examples_seen']==150
                    and r['distinct_training_rows_seen']==150 and r['checkpoint_reload_verified'] is True):
                raise ValueError('Unexpected run metadata')
            runs.append(dict(seed=seed,arm=arm,**r['finetuned'],optimizer_steps=r['optimizer_steps'],
                training_examples_seen=r['training_examples_seen'],distinct_training_rows_seen=r['distinct_training_rows_seen'],
                training_seconds=r['training_seconds'],peak_allocated_bytes=r['peak_allocated_bytes'],
                checkpoint_reload_verified=True,manifest_sha256=hashlib.sha256(mp.read_bytes()).hexdigest(),
                metrics_sha256=hashlib.sha256(rp.read_bytes()).hexdigest()))
    summaries={}
    for arm in plan['arms']:
        scores=[r['macro_f1'] for r in runs if r['arm']==arm]
        mean=statistics.mean(scores)
        summaries[arm]=dict(mean_macro_f1=mean,seed_sd=statistics.stdev(scores),
            difference_from156_full_epochs=mean-previous['summaries']['gliclass'][arm]['mean_macro_f1'],
            difference_from30_pilot=mean-pilot['summaries'][arm]['mean_macro_f1'])
    result=dict(stage='fixed_update_development_ablation',final_test=False,development_rows=36,
        plan_sha256=hashlib.sha256(plan_path.read_bytes()).hexdigest(),runs=runs,summaries=summaries,
        label_order=['urgent','non_urgent','unclear'],limitations=plan['limitations']+[
            'Repeatedly observed historical development set, not an independent real test.',
            'No best-seed selection; training variability is not population uncertainty.'])
    (ROOT/'results/fixed30_update_comparison.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(summaries,indent=2))


if __name__=='__main__':main()
