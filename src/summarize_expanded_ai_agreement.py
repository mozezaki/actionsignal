"""Validate all twelve frozen AI-reference runs and publish only aggregate evidence."""
import argparse
import hashlib
import json
import math
import statistics
from collections import Counter
from pathlib import Path
from prepare_expanded_ai_agreement import ROOT,LABELS,digest,load


def matrix_metrics(matrix):
    if len(matrix)!=4 or any(len(row)!=4 for row in matrix):raise ValueError('Expected four-class matrix including invalid')
    if any(type(v) is not int or v<0 for row in matrix for v in row) or sum(matrix[3]):raise ValueError('Invalid counts/reference labels')
    total=sum(map(sum,matrix))
    if not total:raise ValueError('Empty support')
    per_class={}
    for i,label in enumerate(LABELS):
        support=sum(matrix[i]);predicted=sum(row[i] for row in matrix);tp=matrix[i][i]
        per_class[label]=dict(precision=tp/predicted if predicted else 0,recall=tp/support if support else 0,
            **{'f1-score':2*tp/(support+predicted) if support+predicted else 0},support=support)
    return dict(rows=total,agreement_macro_f1=sum(r['f1-score'] for r in per_class.values())/3,
        agreement_accuracy=sum(matrix[i][i] for i in range(3))/total,per_class=per_class,
        invalid_outputs=sum(row[3] for row in matrix),confusion_matrix=matrix)


def from_predictions(rows):
    order=LABELS+['invalid'];matrix=[[0]*4 for _ in range(4)]
    for r in rows:matrix[order.index(r['reference_label'])][order.index(r['predicted_label'])]+=1
    return matrix_metrics(matrix)


def bootstrap_difference(general,targeted,group_ids,weights):
    import numpy as np
    def sampled_scores(rows):
        index={g:i for i,g in enumerate(group_ids)}
        cms=np.zeros((len(group_ids),3,4),dtype=np.int64)
        for r in rows:cms[index[r['comparison_group']],LABELS.index(r['reference_label']),(LABELS+['invalid']).index(r['predicted_label'])]+=1
        sampled=np.einsum('bg,gij->bij',weights,cms)
        tp=np.stack([sampled[:,i,i] for i in range(3)],axis=1)
        denom=sampled.sum(axis=2)+sampled.sum(axis=1)[:,:3]
        return np.divide(2*tp,denom,out=np.zeros_like(tp,dtype=float),where=denom!=0).mean(axis=1)
    differences=sampled_scores(targeted)-sampled_scores(general)
    return dict(point_difference=from_predictions(targeted)['agreement_macro_f1']-from_predictions(general)['agreement_macro_f1'],
        percentile_95_interval=np.percentile(differences,[2.5,97.5]).tolist())


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--run-root',type=Path,required=True);args=parser.parse_args()
    public=ROOT/'results/expanded_ai_agreement_results.json'
    document=ROOT/'docs/expanded_ai_agreement_results.md'
    if public.exists() or document.exists():raise FileExistsError('Preserve published comparisons')
    plan_path=ROOT/'results/expanded_ai_agreement_plan.json';plan=json.loads(plan_path.read_text())
    references=ROOT/'data/private/expanded_ai_agreement_v1/references.jsonl';rows=load(references)
    if digest(references)!=plan['reference_sha256']:raise ValueError('Frozen reference changed')
    execution=json.loads((args.run_root/'execution_contract.json').read_text())
    if execution['plan_sha256']!=digest(plan_path) or execution['runner_sha256']!=digest(ROOT/'src/run_expanded_ai_agreement.py'):
        raise ValueError('Execution contract changed')
    if execution['final_test'] or execution['independent_human_gold']:raise ValueError('Scope changed')
    byid={r['id']:r for r in rows};group_ids=sorted({r['comparison_group'] for r in rows})
    all_predictions={};runs=[]
    for model in ['tfidf','gliclass']:
        for arm in ['general','targeted']:
            for seed in plan['seeds']:
                folder=args.run_root/f'{model}_{arm}_seed{seed}'
                m=json.loads((folder/'manifest.json').read_text());result=json.loads((folder/'metrics.json').read_text())
                pred=load(folder/'predictions.jsonl')
                if [p['id'] for p in pred]!=[r['id'] for r in rows]:raise ValueError('Incomplete, repeated or reordered predictions')
                if any(p['reference_label']!=byid[p['id']]['label'] or p['comparison_group']!=byid[p['id']]['comparison_group'] for p in pred):
                    raise ValueError('Reference label/group mismatch')
                if any(not math.isfinite(p['seconds']) or p['seconds']<0 for p in pred):raise ValueError('Invalid latency')
                for key,value in execution.items():
                    if m[key]!=value:raise ValueError('Run contract mismatch')
                if (m['model'],m['arm'],m['seed'])!=(model,arm,seed) or not result['historical_control_reproduced']:
                    raise ValueError('Identity/control mismatch')
                if m['train_sha256']!=plan['arm_sha256'][arm] or m['reference_labels_are_model_inputs']:
                    raise ValueError('Training or feature contract changed')
                computed=from_predictions(pred);stored=result['metrics']
                for key in ['agreement_macro_f1','agreement_accuracy','invalid_outputs','rows']:
                    if not math.isclose(computed[key],stored[key],abs_tol=1e-12):raise ValueError('Metric arithmetic mismatch')
                if computed['confusion_matrix']!=stored['confusion_matrix']:raise ValueError('Confusion counts mismatch')
                for label in LABELS:
                    for key,value in computed['per_class'][label].items():
                        if not math.isclose(value,stored['per_class'][label][key],abs_tol=1e-12):raise ValueError('Class metric mismatch')
                slices={source:from_predictions([p for p in pred if byid[p['id']]['source']==source]) for source in sorted({r['source'] for r in rows})}
                length_slices={str(flag):from_predictions([p for p in pred if p.get('input_truncated',False)==flag])
                    for flag in [False,True] if any(p.get('input_truncated',False)==flag for p in pred)}
                runs.append(dict(model=model,arm=arm,seed=seed,**stored,historical_control_reproduced=True,
                    fit_seconds=result.get('fit_seconds'),source_slices=slices,truncation_slices=length_slices,
                    manifest_sha256=digest(folder/'manifest.json'),prediction_sha256=digest(folder/'predictions.jsonl'),
                    metrics_sha256=digest(folder/'metrics.json')))
                all_predictions[(model,arm,seed)]=pred
    import numpy as np
    options=plan['uncertainty'];rng=np.random.default_rng(options['seed'])
    samples=rng.integers(0,len(group_ids),size=(options['resamples'],len(group_ids)))
    weights=np.zeros((options['resamples'],len(group_ids)),dtype=np.int64)
    np.add.at(weights,(np.arange(options['resamples'])[:,None],samples),1)
    summaries={};paired=[]
    for model in ['tfidf','gliclass']:
        summaries[model]={}
        for arm in ['general','targeted']:
            selected=[r for r in runs if r['model']==model and r['arm']==arm]
            values=[r['agreement_macro_f1'] for r in selected]
            summaries[model][arm]=dict(mean_agreement_macro_f1=statistics.mean(values),sample_sd=statistics.stdev(values),
                mean_urgent_recall=statistics.mean(r['per_class']['urgent']['recall'] for r in selected),
                mean_seconds_per_message=statistics.mean(r['mean_seconds_per_message'] for r in selected),
                max_peak_allocated_bytes=max(r['peak_allocated_bytes'] for r in selected),
                truncated_rows_per_run=[r['truncated_rows'] for r in selected])
        for seed in plan['seeds']:
            result=bootstrap_difference(all_predictions[(model,'general',seed)],all_predictions[(model,'targeted',seed)],group_ids,weights)
            paired.append(dict(model=model,seed=seed,**result))
    report=dict(stage=plan['stage'],final_test=False,independent_human_gold=False,reference_rows=len(rows),
        reference_labels=plan['reference_labels'],reference_sources=plan['reference_sources'],comparison_groups=len(group_ids),
        label_order=LABELS+['invalid'],runs=runs,summaries=summaries,paired_targeted_minus_general=paired,
        bootstrap=options,plan_sha256=digest(plan_path),execution_contract_sha256=digest(args.run_root/'execution_contract.json'),
        summarizer_sha256=digest(Path(__file__)),all_twelve_historical_controls_reproduced=True,
        descriptive_slices_status='Source and truncation slices added after initial TF-IDF results for diagnosis; not confirmatory tests.',
        limitations=plan['limitations']+['Agreement metrics evaluate consistency with AI references, not independent human-labeled accuracy.',
            'Group-bootstrap intervals condition on the selected references and cannot correct annotation or sampling bias.',
            'Latency is a single local-host observation; no controlled deployment benchmark is claimed.'])
    public.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    lines=['# Expanded real-message AI-reference agreement','',
        f'All twelve planned runs completed on **{len(rows)} AI-labeled development messages** across {len(group_ids)} conservative source/family groups. There are 87 urgent, 280 non-urgent and 227 unclear references. These are assistant annotations, not independent human gold. The original 36-message results and final-evaluation protocol remain unchanged.','',
        '| System | General macro-F1 agreement | Targeted macro-F1 agreement | General / targeted seed SD |',
        '|---|---:|---:|---:|']
    for model in ['tfidf','gliclass']:
        g=summaries[model]['general'];t=summaries[model]['targeted']
        lines.append(f"| {model} | {g['mean_agreement_macro_f1']:.3f} | {t['mean_agreement_macro_f1']:.3f} | {g['sample_sd']:.3f} / {t['sample_sd']:.3f} |")
    lines+=['','Every seed is included; TF-IDF repeated a deterministic solver. Existing GLiClass checkpoints were reused without retraining or selection. All twelve historical control prediction sets reproduced before the new comparison. No reference label, explanation or group ID was included in model features.','',
        '## Paired group-bootstrap intervals','',
        'Targeted minus general macro-F1 agreement; 5,000 paired resamples of source/family groups, seed 42. Intervals condition on the AI labels and selected messages.','',
        '| Model | Training seed | Difference | 95% percentile interval |','|---|---:|---:|---|']
    for p in paired:lines.append(f"| {p['model']} | {p['seed']} | {p['point_difference']:+.3f} | [{p['percentile_95_interval'][0]:+.3f}, {p['percentile_95_interval'][1]:+.3f}] |")
    lines+=['','## Interpretation and limits','',
        'This larger comparison describes agreement with assistant annotations on historical English NUS/Enron material. It is keyword/model-screening enriched, contains previously exposed development data, and may overlap model pretraining. It does not establish real-user accuracy, modern notification coverage or native Hebrew performance. No result should be relabeled as an independent final test.','',
        'The public aggregate report includes every confusion matrix, class support, urgent recall, invalid-output count, measured input truncation, latency and GPU allocation. Source and truncation slices were added after initial TF-IDF scores as descriptive diagnostics; they are not preregistered confirmatory findings.','',
        'The fixed 384-token GLiClass limit is preserved and measured with actual dataset formatting. TF-IDF uses complete inputs. All private input bodies and per-message predictions remain private. The separate 600-row synthetic extension was not used in these models.','',
        '[Frozen protocol](expanded_ai_agreement_protocol.md) · [Plan](../results/expanded_ai_agreement_plan.json) · [Full aggregate results](../results/expanded_ai_agreement_results.json)','',
        'Reproduce locally with the private frozen references and saved checkpoints using the protocol commands, then `python src/summarize_expanded_ai_agreement.py --run-root runs/private/expanded_ai_agreement_v1`. Existing results are never overwritten.']
    document.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(dict(summaries=summaries,paired=paired),indent=2))


if __name__=='__main__':main()
