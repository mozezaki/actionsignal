"""Frozen exploratory comparison on the already-seen36-row development set."""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from train_gliclass import ROOT,load_checked

PLAN=ROOT/'results/matched1200_experiment_plan.json'
SEEDS=[42,123,2026]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def contract():
    bundle=ROOT/'data/synthetic/matched2400_v1'
    dev=ROOT/'data/private/development36_adjudicated_v1.jsonl'
    manifest=json.loads((bundle/'manifest.json').read_text())
    assert digest(dev)=='93ea0b1c520166b971d73f617d02a33440b29f955df34ec3a84a4bb069efa118'
    for arm in ['general','targeted']:
        path=bundle/f'{arm}.jsonl'
        assert digest(path)==manifest['arm_sha256'][arm]
        train,evaluation=load_checked(path,dev,True)
        assert len(train)==1200 and len(evaluation)==36
    return dict(stage='matched1200_historical_development_not_final',seeds=SEEDS,
        training_rows_per_arm=1200,development_rows=36,development_sha256=digest(dev),
        arm_sha256=manifest['arm_sha256'],training_manifest_sha256=digest(bundle/'manifest.json'),
        epochs=5,expected_optimizer_updates=1200,expected_examples_seen=6000,
        checkpoint_selection='last_epoch_fixed_in_advance',max_updates=None,
        trainer_sha256={name:digest(ROOT/f'src/{name}') for name in ['train_gliclass.py','train_urgency.py']},
        models=['gliclass','tfidf'],planned_runs=12,final_test=False,
        limitations=['Repeatedly used36-row development set; no independent final-test claim.',
          '2088 additions use controlled template rendering; substantial family/phrase reuse.',
          'Same five epochs imply1200 optimizer steps, versus160 at156/arm and30 at30/arm.',
          'Data content, generation method and compute all change; not a causal dataset-size estimate.',
          'All seeds reported; no best-seed or checkpoint selection from these results.',
          'The99 newly AI-reviewed emails are not used in this comparison.'])

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--model',choices=['gliclass','tfidf'])
    p.add_argument('--plan-only',action='store_true')
    a=p.parse_args();current=contract()
    if a.plan_only:
        if PLAN.exists():assert json.loads(PLAN.read_text())==current
        else:PLAN.write_text(json.dumps(current,indent=2)+'\n')
        print('Frozen12-run plan written/verified; no model results consulted.');return
    assert a.model and PLAN.exists()
    assert json.loads(PLAN.read_text())==current
    bundle=ROOT/'data/synthetic/matched2400_v1';dev=ROOT/'data/private/development36_adjudicated_v1.jsonl'
    jobs=[]
    for seed in SEEDS:
        for arm in ['general','targeted']:
            run=ROOT/f'runs/private/{a.model}_reviewed1200_{arm}_seed{seed}'
            if a.model=='tfidf':run=run.with_suffix('.json')
            if run.exists() or run.with_suffix('.log').exists():raise FileExistsError('Inspect existing run before retry; never overwrite')
            jobs.append((seed,arm,run))
    for seed,arm,run in jobs:
        if a.model=='gliclass':
            command=[sys.executable,str(ROOT/'src/train_gliclass.py'),'--train',str(bundle/f'{arm}.jsonl'),
                '--dev',str(dev),'--run',str(run),'--epochs','5','--seed',str(seed),'--allow-ai-reviewed-synthetic']
        else:
            command=[sys.executable,str(ROOT/'src/train_urgency.py'),'--train',str(bundle/f'{arm}.jsonl'),
                '--eval',str(dev),'--out',str(run),'--seed',str(seed),'--allow-ai-reviewed-synthetic']
        print(json.dumps(dict(starting=arm,seed=seed,model=a.model)),flush=True)
        with run.with_suffix('.log').open('w',encoding='utf-8') as log:
            subprocess.run(command,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,check=True)
        result=json.loads((run/'metrics.json' if a.model=='gliclass' else run).read_text())
        score=result['finetuned']['macro_f1'] if a.model=='gliclass' else result['metrics']['macro avg']['f1-score']
        print(json.dumps(dict(completed=arm,seed=seed,model=a.model,macro_f1=score)),flush=True)

if __name__=='__main__':main()
