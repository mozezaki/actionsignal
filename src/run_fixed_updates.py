"""Development-only fixed30-update ablation, specified before observing results."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    bundle = ROOT/'data/synthetic/matched312_v1'
    frozen = json.loads((bundle/'manifest.json').read_text())
    dev = ROOT/'data/private/development36_adjudicated_v1.jsonl'
    if hashlib.sha256(dev.read_bytes()).hexdigest() != frozen['development_sha256']: raise ValueError('Development changed')
    plan = ROOT/'results/fixed30_update_plan.json'
    jobs = [(seed, arm, ROOT/f'runs/private/gliclass_reviewed156_updates30_{arm}_seed{seed}')
            for seed in [42,123,2026] for arm in ['general','targeted']]
    if plan.exists() or any(run.exists() or run.with_suffix('.log').exists() for _,_,run in jobs):
        raise FileExistsError('Preserve earlier plan/runs; inspect before resuming')
    for arm in ['general','targeted']:
        if hashlib.sha256((bundle/f'{arm}.jsonl').read_bytes()).hexdigest() != frozen['arm_sha256'][arm]:
            raise ValueError('Training changed')
    plan.write_text(json.dumps(dict(stage='development_fixed_update_ablation',seeds=[42,123,2026],
        arms=['general','targeted'],max_updates=30,epochs_ceiling=5,selection='fixed_last_update_no_best_seed',
        training_manifest_sha256=hashlib.sha256((bundle/'manifest.json').read_bytes()).hexdigest(),
        trainer_sha256=hashlib.sha256((ROOT/'src/train_gliclass.py').read_bytes()).hexdigest(),
        final_test=False,limitations=['With accumulation5, only150 of156 rows are seen once per seed.',
            'Old30-row five-epoch runs also used150 examples but repeated30 unique rows.',
            'Update budget does not isolate semantic content or template diversity.',
            'Plan written after prior development findings, before these ablation runs.']),indent=2)+'\n')
    for seed,arm,run in jobs:
        print(json.dumps(dict(starting=arm,seed=seed)),flush=True)
        command=[sys.executable,str(ROOT/'src/train_gliclass.py'),'--train',str(bundle/f'{arm}.jsonl'),
                 '--dev',str(dev),'--run',str(run),'--epochs','5','--max-updates','30',
                 '--seed',str(seed),'--allow-ai-reviewed-synthetic']
        with run.with_suffix('.log').open('w',encoding='utf-8') as log:
            subprocess.run(command,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,check=True)
        r=json.loads((run/'metrics.json').read_text())
        if r['optimizer_steps']!=30 or r['training_examples_seen']!=150 or r['distinct_training_rows_seen']!=150:
            raise ValueError('Unexpected actual update/sample count')
        print(json.dumps(dict(completed=arm,seed=seed,macro_f1=r['finetuned']['macro_f1'])),flush=True)


if __name__ == '__main__': main()
