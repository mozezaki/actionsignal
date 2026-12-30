"""Fixed settings across six runs; no adaptive choice or final-test evaluation."""
import argparse
import hashlib
import json
import subprocess
import sys
from train_gliclass import ROOT, load_checked


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--model',choices=['gliclass','tfidf'],required=True);args=p.parse_args()
    bundle=ROOT/'data/synthetic/matched312_v1';manifest=json.loads((bundle/'manifest.json').read_text())
    dev=ROOT/'data/private/development36_adjudicated_v1.jsonl'
    if hashlib.sha256(dev.read_bytes()).hexdigest()!=manifest['development_sha256']:raise ValueError('Development changed')
    jobs=[]
    for seed in manifest['seeds']:
        for arm in ['general','targeted']:
            path=bundle/f'{arm}.jsonl'
            if hashlib.sha256(path.read_bytes()).hexdigest()!=manifest['arm_sha256'][arm]:raise ValueError('Training changed')
            train,_=load_checked(path,dev,True)
            if len(train)!=156:raise ValueError('Wrong size')
            run=ROOT/f'runs/private/{args.model}_reviewed156_{arm}_seed{seed}'
            if args.model=='tfidf':run=run.with_suffix('.json')
            if run.exists() or run.with_suffix('.log').exists():raise FileExistsError('Inspect earlier run before any retry')
            jobs.append((seed,arm,path,run))
    for seed,arm,path,run in jobs:
        if args.model=='gliclass':
            command=[sys.executable,str(ROOT/'src/train_gliclass.py'),'--train',str(path),'--dev',str(dev),
                     '--run',str(run),'--epochs','5','--seed',str(seed),'--allow-ai-reviewed-synthetic']
        else:
            command=[sys.executable,str(ROOT/'src/train_urgency.py'),'--train',str(path),'--eval',str(dev),
                     '--out',str(run),'--seed',str(seed),'--allow-ai-reviewed-synthetic']
        print(json.dumps(dict(starting=arm,seed=seed,model=args.model)),flush=True)
        with run.with_suffix('.log').open('w',encoding='utf-8') as log:
            subprocess.run(command,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,check=True)
        result=json.loads((run/'metrics.json' if args.model=='gliclass' else run).read_text())
        score=result['finetuned']['macro_f1'] if args.model=='gliclass' else result['metrics']['macro avg']['f1-score']
        print(json.dumps(dict(completed=arm,seed=seed,model=args.model,macro_f1=score)),flush=True)


if __name__=='__main__':main()
