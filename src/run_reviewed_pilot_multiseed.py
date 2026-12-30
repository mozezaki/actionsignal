"""Fixed three-seed development experiment on the existing AI-reviewed pilot."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEEDS = (42, 123, 2026)


def main():
    for seed in SEEDS:
        for arm in ('general', 'targeted'):
            run = ROOT / f'runs/private/gliclass_reviewed30_{arm}_seed{seed}'
            # Never silently resume or overwrite an interrupted experiment.
            if run.exists():
                raise FileExistsError(run)
    for seed in SEEDS:
        for arm in ('general', 'targeted'):
            run = ROOT / f'runs/private/gliclass_reviewed30_{arm}_seed{seed}'
            command = [sys.executable, str(ROOT/'src/train_gliclass.py'),
                       '--train', str(ROOT/f'data/synthetic/final_assistant_reviewed_v1/{arm}.jsonl'),
                       '--dev', str(ROOT/'data/private/development36_adjudicated_v1.jsonl'),
                       '--run', str(run), '--epochs', '5', '--seed', str(seed),
                       '--allow-ai-reviewed-synthetic']
            print(json.dumps({'starting': arm, 'seed': seed}), flush=True)
            with run.with_suffix('.log').open('w', encoding='utf-8') as log:
                subprocess.run(command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, check=True)
            metrics = json.loads((run/'metrics.json').read_text())
            print(json.dumps({'completed': arm, 'seed': seed,
                              'macro_f1': metrics['finetuned']['macro_f1'],
                              'reload_verified': metrics['checkpoint_reload_verified']}), flush=True)


if __name__ == '__main__':
    main()
