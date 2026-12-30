"""Publish matched pilot results without message-level predictions."""
import hashlib
import json
import statistics
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def main():
    gli=json.loads((ROOT/'results/gliclass_reviewed_pilot_multiseed.json').read_text())
    runs=[]
    for arm in ('general','targeted'):
        for seed in (42,123,2026):
            path=ROOT/f'runs/private/tfidf_reviewed30_{arm}_seed{seed}.json'
            r=json.loads(path.read_text(encoding='utf-8'))
            match=next(x for x in gli['runs'] if x['arm']==arm and x['seed']==seed)
            if (r['train_sha256']!=match['train_sha256'] or r['eval_sha256']!=match['dev_sha256']
                    or r['n_train']!=30 or r['n_eval']!=36 or not r['exploratory_ai_reviewed_training']):
                raise ValueError('Unmatched data or review mode')
            runs.append(dict(arm=arm,seed=seed,model=r['model'],sklearn_version=r['sklearn_version'],
                             train_sha256=r['train_sha256'],eval_sha256=r['eval_sha256'],
                             runner_sha256=r['runner_sha256'],result_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                             accuracy=r['accuracy'],metrics=r['metrics'],confusion_matrix=r['confusion_matrix'],
                             label_order=r['label_order']))
    summaries={}
    for arm in ('general','targeted'):
        scores=[r['metrics']['macro avg']['f1-score'] for r in runs if r['arm']==arm]
        summaries[arm]=dict(mean_macro_f1=statistics.mean(scores),sample_sd_macro_f1=statistics.stdev(scores),
                           gliclass_mean_macro_f1=gli['summaries'][arm]['mean_macro_f1'],
                           gliclass_minus_tfidf=gli['summaries'][arm]['mean_macro_f1']-statistics.mean(scores))
    result=dict(stage='matched_30_per_arm_historical_development',final_test=False,
                seeds=[42,123,2026],summaries=summaries,tfidf_runs=runs,
                gliclass_report_sha256=hashlib.sha256((ROOT/'results/gliclass_reviewed_pilot_multiseed.json').read_bytes()).hexdigest(),
                limitations=['Previously seen 36-message development set; not a final test.',
                             'AI self-reviewed synthetic labels, 30 per arm.',
                             'Default lbfgs logistic solver is effectively deterministic here; repeated seeds do not create independent data.',
                             'Seed standard deviation is not population uncertainty.',
                             'No hyperparameter search; model families have different inductive biases and training procedures.'])
    (ROOT/'results/reviewed_pilot_model_comparison.json').write_text(json.dumps(result,indent=2)+'\n')
    lines=['# Matched reviewed-pilot model comparison','',
           'Both model families use exactly the same30 training messages per arm and36 previously seen real development messages. Source hashes are checked for every paired run. Input fields are receipt timestamp, subject and body. No final-test data were evaluated.','',
           '| Model | Arm | Mean macro-F1 | Seed sample SD |','|---|---|---:|---:|']
    for arm,s in summaries.items():
        lines.append(f"| Character TF-IDF + logistic regression | {arm} | {s['mean_macro_f1']:.4f} | {s['sample_sd_macro_f1']:.4f} |")
        lines.append(f"| Fine-tuned GLiClass | {arm} | {s['gliclass_mean_macro_f1']:.4f} | {gli['summaries'][arm]['sample_sd_macro_f1']:.4f} |")
    lines+=['','TF-IDF uses character3–5grams, balanced logistic regression C=1, max_iter=2000 and default lbfgs. Seeds42/123/2026 are recorded, but this solver is effectively deterministic here; zero seed variation is not certainty about real-world performance. GLiClass uses five fixed epochs and full-weight training. No best seed was selected.','',
            'In this pilot, targeted training improves GLiClass mean macro-F1 but reduces TF-IDF macro-F1. The observed effect is model-dependent; these data do not support a universal benefit from targeted generation.','',
            'These results are exploratory. Both arms have only30 assistant-self-reviewed synthetic rows. The36 real development messages have been reused throughout development. Final conclusions require larger training arms and genuinely held-out human-reviewed real evaluation.','',
            'Reproduce with `python src/run_reviewed_tfidf_multiseed.py`, then `python src/summarize_reviewed_model_comparison.py`. The GLiClass aggregate must already exist. Full per-class results and confusion matrices are in `results/reviewed_pilot_model_comparison.json`; message-level predictions stay private.','']
    (ROOT/'docs/reviewed_pilot_model_comparison.md').write_text('\n'.join(lines),encoding='utf-8')
    print(json.dumps(summaries,indent=2))


if __name__=='__main__':main()
