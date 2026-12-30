"""Exploratory writing-system slices; not manually verified language labels."""
import hashlib
import json
import statistics
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
LABELS=['urgent','non_urgent','unclear']


def script_group(row):
    text=(row.get('subject') or '')+' '+row['text']
    letters=[c for c in text if c.isalpha()]
    fraction=sum('\u0590'<=c<='\u05ff' for c in letters)/len(letters) if letters else 0
    return 'hebrew_majority' if fraction>=.5 else 'mixed_hebrew_minority' if fraction>0 else 'no_hebrew_letters'


def main():
    source=ROOT/'data/private/development36_adjudicated_v1.jsonl';raw=source.read_bytes()
    digest=hashlib.sha256(raw).hexdigest()
    if digest!='93ea0b1c520166b971d73f617d02a33440b29f955df34ec3a84a4bb069efa118':raise ValueError('Unexpected development snapshot')
    data=[json.loads(s) for s in raw.decode('utf-8').splitlines()];by_id={r['id']:r for r in data}
    slices={name:[r for r in data if script_group(r)==name] for name in sorted({script_group(r) for r in data})}
    results=[]
    for condition,prefix in [('pilot30','gliclass_reviewed30'),('expanded156','gliclass_reviewed156'),('expanded30_updates','gliclass_reviewed156_updates30')]:
        for arm in ['general','targeted']:
            for seed in [42,123,2026]:
                run=ROOT/f'runs/private/{prefix}_{arm}_seed{seed}'
                manifest=json.loads((run/'manifest.json').read_text())
                if manifest['dev_sha256']!=digest:raise ValueError('Development mismatch')
                p=run/'finetuned_predictions.jsonl';pred=[json.loads(s) for s in p.read_text().splitlines()]
                if len(pred)!=36 or {r['id'] for r in pred}!=set(by_id):raise ValueError('Predictions not aligned')
                predictions={r['id']:r for r in pred}
                if any(r['true_label']!=by_id[r['id']]['label'] or r['predicted_label'] not in LABELS for r in pred):raise ValueError('Prediction/gold mismatch')
                for name,rows in slices.items():
                    cm=[[0]*3 for _ in range(3)]
                    for row in rows:cm[LABELS.index(row['label'])][LABELS.index(predictions[row['id']]['predicted_label'])]+=1
                    support=[sum(row) for row in cm]
                    f1=[2*cm[i][i]/(support[i]+sum(row[i] for row in cm)) if support[i]+sum(row[i] for row in cm) else 0 for i in range(3)]
                    results.append(dict(condition=condition,arm=arm,seed=seed,script_slice=name,n=len(rows),
                        confusion_matrix=cm,macro_f1_fixed_three_classes=statistics.mean(f1),
                        accuracy=sum(cm[i][i] for i in range(3))/len(rows),
                        urgent_recall=cm[0][0]/support[0] if support[0] else None,
                        prediction_sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
    summaries=[]
    for condition in ['pilot30','expanded156','expanded30_updates']:
        for arm in ['general','targeted']:
            for name in slices:
                selected=[r for r in results if r['condition']==condition and r['arm']==arm and r['script_slice']==name]
                summaries.append(dict(condition=condition,arm=arm,script_slice=name,
                    mean_macro_f1=statistics.mean(r['macro_f1_fixed_three_classes'] for r in selected),
                    seed_sd=statistics.stdev(r['macro_f1_fixed_three_classes'] for r in selected)))
    report=dict(stage='posthoc_script_slice_development_analysis',final_test=False,development_sha256=digest,
        slices={name:dict(n=len(rows),class_support=dict(Counter(r['label'] for r in rows))) for name,rows in slices.items()},
        method='Hebrew Unicode letters / all alphabetic characters in subject+body: >=50% majority, >0% minority, otherwise none.',
        summaries=summaries,runs=results,runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        limitations=['Writing-system heuristic, not verified language or nationality; English text can contain Hebrew merchant names.',
            'Posthoc analysis of repeatedly seen36-row development data; no retraining or new final evaluation.',
            'All three classes stay in macro-F1; absent classes contribute zero. Always inspect support.',
            'Different class/domain mixes and tiny subsets prevent causal language-performance claims.',
            'Seed spread is training variation on repeated rows, not population uncertainty.'])
    (ROOT/'results/script_slice_development.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(dict(slices=report['slices'],summaries=summaries),indent=2))


if __name__=='__main__':main()
