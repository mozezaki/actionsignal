"""Run the matched cheap baseline on the reviewed pilot, never final test data."""
import json
import subprocess
import sys
from pathlib import Path
from train_gliclass import load_checked

ROOT = Path(__file__).resolve().parents[1]
SEEDS = (42, 123, 2026)


def main():
    dev = ROOT/'data/private/development36_adjudicated_v1.jsonl'
    for arm in ('general','targeted'):
        load_checked(ROOT/f'data/synthetic/final_assistant_reviewed_v1/{arm}.jsonl', dev, True)
        for seed in SEEDS:
            if (ROOT/f'runs/private/tfidf_reviewed30_{arm}_seed{seed}.json').exists():
                raise FileExistsError('Preserve existing runs')
    for arm in ('general','targeted'):
        for seed in SEEDS:
            out = ROOT/f'runs/private/tfidf_reviewed30_{arm}_seed{seed}.json'
            command = [sys.executable,str(ROOT/'src/train_urgency.py'),
                       '--train',str(ROOT/f'data/synthetic/final_assistant_reviewed_v1/{arm}.jsonl'),
                       '--eval',str(dev),'--out',str(out),'--seed',str(seed),'--allow-ai-reviewed-synthetic']
            with out.with_suffix('.log').open('w',encoding='utf-8') as log:
                subprocess.run(command,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,check=True)
            result=json.loads(out.read_text(encoding='utf-8'))
            print(json.dumps({'arm':arm,'seed':seed,'macro_f1':result['metrics']['macro avg']['f1-score']}),flush=True)


if __name__=='__main__':main()
