"""Publish aggregate legacy development results without message-level predictions."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    runs = {}
    for arm in ['general', 'targeted']:
        folder = ROOT / 'runs/private' / f'gliclass_legacy_{arm}_seed42'
        runs[arm] = {name: json.loads((folder / f'{name}.json').read_text())
                     for name in ['manifest', 'metrics']}
    left, right = [runs[arm]['manifest'] for arm in ['general', 'targeted']]
    for key in ['revision', 'seed', 'epochs', 'learning_rate', 'weight_decay',
                'micro_batch', 'accumulation_steps', 'max_length', 'dev_sha256',
                'script_sha256', 'label_order', 'label_descriptions', 'train_rows']:
        if left[key] != right[key]:
            raise ValueError(f'Unmatched comparison: {key}')
    for run in runs.values():
        if run['metrics']['final_test'] or not run['metrics']['checkpoint_reload_verified']:
            raise ValueError('Expected verified exploratory development run')
    report = dict(
        stage='historical_small_data_exploration', final_test=False, runs=runs,
        limitations=[
            'Only 15 previously reviewed synthetic training rows per arm and one seed.',
            'Evaluation uses 36 previously seen real development rows, not an independent test.',
            'Historical training arms are not the new 2400-row matched corpus.',
            'Training time excludes loading, evaluation, checkpoint saving and reload verification.',
            'Input token-length counts exclude the internal classification label prompt.',
            'No evidence here that targeted augmentation improves performance.'
        ])
    path = ROOT / 'results/gliclass_legacy_development.json'
    path.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(path)


if __name__ == '__main__': main()
