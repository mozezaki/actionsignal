"""Compare class errors from published aggregates without reading real texts."""
import hashlib
import argparse
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LABELS = ['urgent', 'non_urgent', 'unclear']


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--include1200',action='store_true')
    args=parser.parse_args()
    paths = [ROOT/'results/gliclass_reviewed_pilot_multiseed.json', ROOT/'results/matched156_model_comparison.json']
    old, new = [json.loads(path.read_text()) for path in paths]
    conditions=[(30, old['runs']), (156, [r for r in new['runs'] if r['model'] == 'gliclass'])]
    if args.include1200:
        paths.append(ROOT/'results/matched1200_model_comparison.json')
        expanded=json.loads(paths[-1].read_text())
        conditions.append((1200, [r for r in expanded['runs'] if r['model']=='gliclass']))
    rows = []
    for size, runs in conditions:
        for arm in ['general', 'targeted']:
            selected = sorted([r for r in runs if r['arm'] == arm], key=lambda r: r['seed'])
            if sorted(r['seed'] for r in selected) != [42, 123, 2026]: raise ValueError('Unexpected seeds')
            metrics = [r['finetuned'] if size == 30 else r for r in selected]
            for run, metric in zip(selected, metrics):
                if run.get('dev_sha256', run.get('development_sha256')) != '93ea0b1c520166b971d73f617d02a33440b29f955df34ec3a84a4bb069efa118':
                    raise ValueError('Development snapshot mismatch')
                if [sum(row) for row in metric['confusion_matrix']] != [6, 19, 11]: raise ValueError('Unexpected support/order')
            by_class = {label: {key: statistics.mean(m['per_class'][label][key] for m in metrics)
                               for key in ['precision', 'recall', 'f1-score']} for label in LABELS}
            rows.append(dict(training_rows_per_arm=size, arm=arm, class_means=by_class,
                urgent_correct_per_seed=[m['confusion_matrix'][0][0] for m in metrics],
                missed_urgent_per_seed=[6-m['confusion_matrix'][0][0] for m in metrics],
                false_urgent_per_seed=[sum(m['confusion_matrix'][i][0] for i in [1, 2]) for m in metrics],
                predicted_class_counts_per_seed=[[sum(m['confusion_matrix'][i][j] for i in range(3)) for j in range(3)] for m in metrics]))
    result = dict(stage='historical_development_error_comparison', final_test=False,
        rows=36, class_support=dict(zip(LABELS,[6,19,11])), seeds=[42,123,2026], label_order=LABELS,
        conditions=rows, source_sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
        limitations=['Same36 messages repeated across seeds, not108 independent examples.',
                     'Only six urgent messages; one changes per-run urgent recall by16.7 percentage points.',
                     'Class-level aggregates cannot establish message-level causes or paired significance.',
                     'Training volume, update count and content mix changed together.',
                     'No private text or identifiers were read by this analysis.'])
    filename='expansion1200_error_comparison.json' if args.include1200 else 'expansion_error_comparison.json'
    (ROOT/'results'/filename).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(rows,indent=2))


if __name__ == '__main__': main()
