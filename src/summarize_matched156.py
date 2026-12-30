"""Validate and aggregate the six fixed runs from each model without private predictions."""
import hashlib
import json
import statistics
from pathlib import Path
from train_gliclass import ROOT


def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    bundle=ROOT/'data/synthetic/matched312_v1'
    manifest=json.loads((bundle/'manifest.json').read_text())
    previous_gli=json.loads((ROOT/'results/gliclass_reviewed_pilot_multiseed.json').read_text())
    previous_both=json.loads((ROOT/'results/reviewed_pilot_model_comparison.json').read_text())
    runs=[];config=None
    for arm in ['general','targeted']:
        if digest(bundle/f'{arm}.jsonl')!=manifest['arm_sha256'][arm]:raise ValueError('Training bundle changed')
        for seed in manifest['seeds']:
            folder=ROOT/f'runs/private/gliclass_reviewed156_{arm}_seed{seed}'
            m=json.loads((folder/'manifest.json').read_text());r=json.loads((folder/'metrics.json').read_text())
            settings={k:m[k] for k in ['model','revision','epochs','learning_rate','weight_decay','micro_batch',
                'accumulation_steps','max_length','checkpoint_selection','label_order','label_descriptions','script_sha256','precision','packages']}
            if config is None:config=settings
            if settings!=config or settings!=previous_gli['configuration']:raise ValueError('Training configuration changed')
            if not(m['train_rows']==156 and m['dev_rows']==36 and m['seed']==seed and m['epochs']==5
                   and m['allow_ai_reviewed_synthetic'] and r['checkpoint_reload_verified'] and not r['final_test']
                   and r['optimizer_steps']==160 and m['train_sha256']==manifest['arm_sha256'][arm]
                   and m['dev_sha256']==manifest['development_sha256']):raise ValueError('Run contract mismatch')
            runs.append(dict(model='gliclass',arm=arm,seed=seed,macro_f1=r['finetuned']['macro_f1'],
                accuracy=r['finetuned']['accuracy'],per_class=r['finetuned']['per_class'],confusion_matrix=r['finetuned']['confusion_matrix'],
                train_sha256=m['train_sha256'],development_sha256=m['dev_sha256'],
                metrics_sha256=digest(folder/'metrics.json'),manifest_sha256=digest(folder/'manifest.json'),
                training_seconds=r['training_seconds'],peak_allocated_bytes=r['peak_allocated_bytes'],
                optimizer_steps=r['optimizer_steps'],checkpoint_reload_verified=True))
            path=ROOT/f'runs/private/tfidf_reviewed156_{arm}_seed{seed}.json';t=json.loads(path.read_text())
            if not(t['train_sha256']==m['train_sha256'] and t['eval_sha256']==m['dev_sha256'] and t['n_train']==156
                   and t['n_eval']==36 and t['exploratory_ai_reviewed_training']):raise ValueError('TF-IDF data mismatch')
            runs.append(dict(model='tfidf',arm=arm,seed=seed,macro_f1=t['metrics']['macro avg']['f1-score'],
                accuracy=t['accuracy'],per_class=t['metrics'],confusion_matrix=t['confusion_matrix'],
                train_sha256=t['train_sha256'],development_sha256=t['eval_sha256'],result_sha256=digest(path),
                runner_sha256=t['runner_sha256'],sklearn_version=t['sklearn_version']))
    summaries={}
    for model in ['gliclass','tfidf']:
        summaries[model]={}
        for arm in ['general','targeted']:
            values=[r['macro_f1'] for r in runs if r['model']==model and r['arm']==arm]
            prior=previous_gli['summaries'][arm]['mean_macro_f1'] if model=='gliclass' else previous_both['summaries'][arm]['mean_macro_f1']
            summaries[model][arm]=dict(mean_macro_f1=statistics.mean(values),sample_sd_macro_f1=statistics.stdev(values),
                previous30_mean_macro_f1=prior,change_from30=statistics.mean(values)-prior)
        summaries[model]['paired_targeted_minus_general']=[dict(seed=seed,difference=
            next(r['macro_f1'] for r in runs if r['model']==model and r['arm']=='targeted' and r['seed']==seed)-
            next(r['macro_f1'] for r in runs if r['model']==model and r['arm']=='general' and r['seed']==seed)) for seed in manifest['seeds']]
    report=dict(stage='matched156_historical_development_not_final',training_rows_per_arm=156,development_rows=36,
        final_test=False,configuration=config,training_manifest_sha256=digest(bundle/'manifest.json'),
        label_order=['urgent','non_urgent','unclear'],runs=runs,summaries=summaries,
        summarizer_sha256=digest(Path(__file__)),
        limitations=['Repeatedly seen36-row real development set; no final real-test evaluation.',
            'Only156 AI-self-reviewed training messages per arm; final target1200/arm remains unmet.',
            'No best-seed selection; last epoch fixed in advance for all runs.',
            'Dataset expansion and optimizer updates both increase relative to30/arm, so this is not a fixed-compute size effect.',
            'Seed spread is training variability, not population confidence.',
            'TF-IDF lbfgs seeds are effectively deterministic, not independent replications.',
            'Data design changes content and method strata; matched marginal counts do not isolate every causal factor.'])
    (ROOT/'results/matched156_model_comparison.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(summaries,indent=2))


if __name__=='__main__':main()
