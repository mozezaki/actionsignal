"""Validate all frozen1200-per-arm runs and publish aggregate development evidence."""
import json
import statistics
from pathlib import Path
from run_matched1200 import ROOT,PLAN,contract,digest,SEEDS
from check_final_evidence import check_run

def main():
    plan=json.loads(PLAN.read_text());assert plan==contract()
    prior=json.loads((ROOT/'results/matched156_model_comparison.json').read_text())
    runs=[];configuration=None
    fields=['model','revision','epochs','learning_rate','weight_decay','micro_batch',
        'accumulation_steps','max_length','checkpoint_selection','label_order','label_descriptions','precision','packages']
    for arm in ['general','targeted']:
        for seed in SEEDS:
            folder=ROOT/f'runs/private/gliclass_reviewed1200_{arm}_seed{seed}'
            m=json.loads((folder/'manifest.json').read_text());r=json.loads((folder/'metrics.json').read_text())
            settings={k:m[k] for k in fields}
            assert settings=={k:prior['configuration'][k] for k in fields},'Training settings changed'
            if configuration is None:configuration=settings
            assert settings==configuration
            assert m['train_rows']==1200 and m['dev_rows']==36 and m['seed']==seed and m['epochs']==5
            assert m['script_sha256']==plan['trainer_sha256']['train_gliclass.py']
            assert m['train_sha256']==plan['arm_sha256'][arm] and m['dev_sha256']==plan['development_sha256']
            assert m['max_updates'] is None and m['allow_ai_reviewed_synthetic']
            assert r['checkpoint_reload_verified'] and not r['final_test']
            assert r['optimizer_steps']==1200 and r['training_examples_seen']==6000 and r['distinct_training_rows_seen']==1200
            run=dict(model='gliclass',arm=arm,seed=seed,macro_f1=r['finetuned']['macro_f1'],accuracy=r['finetuned']['accuracy'],
                per_class=r['finetuned']['per_class'],confusion_matrix=r['finetuned']['confusion_matrix'],
                train_sha256=m['train_sha256'],development_sha256=m['dev_sha256'],
                metrics_sha256=digest(folder/'metrics.json'),manifest_sha256=digest(folder/'manifest.json'),
                training_seconds=r['training_seconds'],peak_allocated_bytes=r['peak_allocated_bytes'],
                optimizer_steps=r['optimizer_steps'],training_examples_seen=r['training_examples_seen'],
                distinct_training_rows_seen=r['distinct_training_rows_seen'],checkpoint_reload_verified=True)
            check_run(run,[6,19,11]);runs.append(run)
            path=ROOT/f'runs/private/tfidf_reviewed1200_{arm}_seed{seed}.json';t=json.loads(path.read_text())
            assert t['train_sha256']==m['train_sha256'] and t['eval_sha256']==m['dev_sha256']
            assert t['n_train']==1200 and t['n_eval']==36 and t['seed']==seed and t['exploratory_ai_reviewed_training']
            assert t['runner_sha256']==plan['trainer_sha256']['train_urgency.py']
            run=dict(model='tfidf',arm=arm,seed=seed,macro_f1=t['metrics']['macro avg']['f1-score'],accuracy=t['accuracy'],
                per_class=t['metrics'],confusion_matrix=t['confusion_matrix'],train_sha256=t['train_sha256'],
                development_sha256=t['eval_sha256'],result_sha256=digest(path),sklearn_version=t['sklearn_version'])
            check_run(run,[6,19,11]);runs.append(run)
    summaries={}
    for model in ['gliclass','tfidf']:
        summaries[model]={}
        for arm in ['general','targeted']:
            values=[r['macro_f1'] for r in runs if r['model']==model and r['arm']==arm]
            previous=prior['summaries'][model][arm]
            summaries[model][arm]=dict(mean_macro_f1=statistics.mean(values),sample_sd_macro_f1=statistics.stdev(values),
                previous156_mean_macro_f1=previous['mean_macro_f1'],previous30_mean_macro_f1=previous['previous30_mean_macro_f1'],
                change_from156=statistics.mean(values)-previous['mean_macro_f1'],
                mean_urgent_recall=statistics.mean(r['per_class']['urgent']['recall'] for r in runs if r['model']==model and r['arm']==arm))
        summaries[model]['paired_targeted_minus_general']=[dict(seed=s,difference=
            next(r['macro_f1'] for r in runs if r['model']==model and r['arm']=='targeted' and r['seed']==s)-
            next(r['macro_f1'] for r in runs if r['model']==model and r['arm']=='general' and r['seed']==s)) for s in SEEDS]
    result=dict(stage=plan['stage'],training_rows_per_arm=1200,development_rows=36,final_test=False,
        label_order=['urgent','non_urgent','unclear'],configuration=configuration,runs=runs,summaries=summaries,
        plan_sha256=digest(PLAN),summarizer_sha256=digest(Path(__file__)),limitations=plan['limitations']+[
            'Seed SD is training variability, not a population confidence interval.',
            'TF-IDF seeds repeat a deterministic solver and are not independent replications.',
            'Only six urgent development cases; urgent recall changes in steps of1/6 per model.'])
    (ROOT/'results/matched1200_model_comparison.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(summaries,indent=2))
    lines=['# Matched1,200-per-arm development comparison','',
        'All twelve frozen runs completed: six full-weight GLiClass fine-tunes and six TF-IDF fits. Evaluation uses the same36 previously seen real messages (6urgent,19non-urgent,11unclear). This is development evidence, not an independent final test.','',
        '| Model / arm |30 training rows|156 training rows|1,200 training rows|Seed SD at1,200|',
        '|---|---:|---:|---:|---:|']
    for model in ['gliclass','tfidf']:
        for arm in ['general','targeted']:
            s=summaries[model][arm]
            lines.append(f'|{model} / {arm}|{s["previous30_mean_macro_f1"]:.3f}|{s["previous156_mean_macro_f1"]:.3f}|{s["mean_macro_f1"]:.3f}|{s["sample_sd_macro_f1"]:.3f}|')
    lines+=['','Scores are three-seed mean macro-F1. No best-seed result is selected. The same model revision, five epochs, learning rate, precision, sequence length and last-epoch rule were used. At1,200 rows each neural run takes1,200 optimizer steps and6,000 example presentations; all1,200 unique training rows were seen and all six saved checkpoints reloaded correctly.',
        '', 'This is not a controlled size-only learning curve: generation method/content and optimizer updates changed with size. The additions contain substantial template reuse. General triplets use different tasks; targeted triplets retain a task and alter action/timing. Both arms use matched generation methods and class/language/domain counts.',
        '', '## Reproduce', '', '```powershell','python src/expand_synthetic_2400.py','python src/run_matched1200.py --plan-only','python src/run_matched1200.py --model tfidf','python src/run_matched1200.py --model gliclass','python src/summarize_matched1200.py','```','',
        'The private development file is required for model runs. Existing run paths are never overwritten. Public aggregate arithmetic can be checked without the private messages using `python src/check_final_evidence.py`. Data and trainer hashes are frozen in `results/matched1200_experiment_plan.json`; detailed aggregate results are in `results/matched1200_model_comparison.json`. The99 newly reviewed emails were not used here.']
    (ROOT/'docs/matched1200_model_comparison.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')

if __name__=='__main__':main()
