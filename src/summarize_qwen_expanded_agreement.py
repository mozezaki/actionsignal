"""Validate four local Qwen runs and compare fixed predictions using paired groups."""
import argparse
import json
import math
from collections import Counter
from pathlib import Path
from prepare_expanded_ai_agreement import ROOT,digest,load
from run_qwen_expanded_agreement import PLAN,REFERENCES,VARIANTS,decode_result
from summarize_expanded_ai_agreement import from_predictions,bootstrap_difference


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--run-root',type=Path,required=True)
    parser.add_argument('--baseline-root',type=Path,required=True);args=parser.parse_args()
    public=ROOT/'results/qwen_expanded_agreement_results.json';document=ROOT/'docs/qwen_expanded_agreement_results.md'
    if public.exists() or document.exists():raise FileExistsError('Preserve existing summary')
    plan=json.loads(PLAN.read_text(encoding='utf-8'));rows=load(REFERENCES)
    if digest(REFERENCES)!=plan['reference_sha256']:raise ValueError('References changed')
    if plan['final_test'] or plan['independent_human_gold']:raise ValueError('Wrong scope')
    for name,sha in plan['code_sha256'].items():
        if digest(ROOT/'src'/name)!=sha:raise ValueError('Frozen code changed')
    byid={r['id']:r for r in rows};allpred={};runs=[]
    for variant in VARIANTS:
        folder=args.run_root/variant;stored=json.loads((folder/'metrics.json').read_text())
        identity=json.loads((folder/'identity.json').read_text());pred=load(folder/'predictions.jsonl')
        if identity['plan_sha256']!=digest(PLAN) or stored['predictions_sha256']!=digest(folder/'predictions.jsonl'):
            raise ValueError('Run/plan hash mismatch')
        if [p['id'] for p in pred]!=[r['id'] for r in rows]:raise ValueError('Incomplete/reordered predictions')
        settings=plan['variants'][variant]
        if identity['model']!=settings['model'] or identity['revision']!=settings['revision']:raise ValueError('Model mismatch')
        for row,item in zip(rows,pred):
            if item['reference_label']!=row['label'] or item['comparison_group']!=row['comparison_group']:
                raise ValueError('Reference metadata mismatch')
            label,facts,error=decode_result(variant,item['response'],row)
            if (label,facts,error)!=(item['predicted_label'],item['facts'],item['parse_error']):raise ValueError('Parser/policy replay mismatch')
            if item['input_truncated'] or item['input_tokens']>8192:raise ValueError('Unexpected input truncation')
            if item['output_tokens']>settings['max_new_tokens']:raise ValueError('Output limit mismatch')
        if settings['historical_control_required'] and stored['historical_control_labels_reproduced'] is not True:
            raise ValueError('Historical control did not reproduce')
        computed=from_predictions(pred);metrics=stored['metrics']
        if computed['confusion_matrix']!=metrics['confusion_matrix']:raise ValueError('Confusion mismatch')
        for key in ['agreement_macro_f1','agreement_accuracy','rows','invalid_outputs']:
            if not math.isclose(computed[key],metrics[key],abs_tol=1e-12):raise ValueError('Metric mismatch')
        errors=dict(Counter(p['parse_error'] for p in pred if p['parse_error']))
        if errors!=stored['structural_errors']:raise ValueError('Error counts mismatch')
        source_slices={s:from_predictions([p for p in pred if byid[p['id']]['source']==s]) for s in plan['reference_sources']}
        runs.append(dict(variant=variant,model=settings['model'],revision=settings['revision'],**metrics,
            structural_errors=errors,action_status_counts=stored['action_status_counts'],source_slices=source_slices,
            historical_control_labels_reproduced=stored['historical_control_labels_reproduced'],
            max_input_tokens_observed=stored['max_input_tokens_observed'],mean_output_tokens=stored['mean_output_tokens'],
            prediction_sha256=digest(folder/'predictions.jsonl'),metrics_sha256=digest(folder/'metrics.json')))
        allpred[variant]=pred
    import numpy as np
    groups=sorted({r['comparison_group'] for r in rows});b=plan['bootstrap'];rng=np.random.default_rng(b['seed'])
    samples=rng.integers(0,len(groups),size=(b['resamples'],len(groups)))
    weights=np.zeros((b['resamples'],len(groups)),dtype=np.int64)
    np.add.at(weights,(np.arange(b['resamples'])[:,None],samples),1)
    pairs=[('qwen3_three','qwen3_zero'),('qwen3_extract','qwen3_three'),('qwen35_zero','qwen3_zero')]
    baseline=json.loads((ROOT/'results/expanded_ai_agreement_results.json').read_text())
    for arm in ['general','targeted']:
        for seed in [42,123,2026]:
            key=f'gliclass_{arm}_seed{seed}';path=args.baseline_root/key/'predictions.jsonl'
            old=next(r for r in baseline['runs'] if (r['model'],r['arm'],r['seed'])==('gliclass',arm,seed))
            if digest(path)!=old['prediction_sha256']:raise ValueError('Baseline predictions changed')
            allpred[key]=load(path)
            if [p['id'] for p in allpred[key]]!=[r['id'] for r in rows]:raise ValueError('Unpaired baseline')
            pairs.append(('qwen3_three',key))
    paired=[dict(comparison=left+' minus '+right,**bootstrap_difference(allpred[right],allpred[left],groups,weights)) for left,right in pairs]
    result=dict(stage=plan['stage'],final_test=False,independent_human_gold=False,
        reference_rows=len(rows),reference_labels=plan['reference_labels'],reference_sources=plan['reference_sources'],comparison_groups=len(groups),
        runs=runs,paired_comparisons=paired,bootstrap=b,plan_sha256=digest(PLAN),
        baseline_result_sha256=digest(ROOT/'results/expanded_ai_agreement_results.json'),
        summarizer_sha256=digest(Path(__file__)),parser_policy_replay_verified=True,
        limitations=plan['limitations'],
        execution_note='Qwen3.5 logged reference PyTorch fallbacks for causal_conv1d and gated-delta kernels. Latencies reflect this local configuration, not optimized architecture-level speed comparisons.')
    public.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    lines=['# Qwen agreement on 594 real-source messages','',
        'All four planned local Qwen variants completed on the same 594 assistant-labeled development messages and 135 groups. These are AI-reference agreement results, not independent human-gold accuracy. No real-body generation, annotation relabeling or final-test approval occurred.','',
        '| Variant | Macro-F1 agreement | Urgent recall | Invalid | Seconds/message |',
        '|---|---:|---:|---:|---:|']
    for r in runs:lines.append(f"| {r['variant']} | {r['agreement_macro_f1']:.3f} | {r['per_class']['urgent']['recall']:.3f} | {r['invalid_outputs']} | {r['mean_seconds_per_message']:.3f} |")
    lines+=['','All three Qwen3 historical control-label sets reproduced. Qwen3.5 has no corresponding historical control. Its source-screening role creates a possible annotation-family bias; its agreement must not be treated as independently verified correctness. The three-shot condition retains its historical Hebrew examples even though the expanded references are English.','',
        '## Paired group-bootstrap comparisons','',
        '5,000 resamples, seed 42; 95% percentile intervals. All six GLiClass seeds/arms are compared, without choosing a best seed. Intervals condition on AI references and are descriptive, without multiplicity correction.','',
        '| Comparison | Difference | Interval |','|---|---:|---|']
    for p in paired:lines.append(f"| {p['comparison']} | {p['point_difference']:+.3f} | [{p['percentile_95_interval'][0]:+.3f}, {p['percentile_95_interval'][1]:+.3f}] |")
    lines+=['','## Limits and reproduction','',
        'There is no input truncation in these Qwen runs. Direct outputs are capped at 64 tokens; extraction at 320. Invalid structured outputs and unsupported evidence remain errors. Parsing validates literal evidence but not semantic extraction correctness. Source slices, token counts, peak GPU allocation and structural-error counts are in the aggregate report; raw text, responses and facts remain private.','',
        result['execution_note']+' Generation timing excludes model loading and input tokenization; these are single-machine observations, not deployment benchmarks.','',
        'The amendment was frozen after the TF-IDF/GLiClass results, before Qwen scoring. It does not retroactively preregister earlier analyses. Historical public messages may occur in pretraining, and all selected references were development-exposed. The separate 600 synthetic candidates were not training material for these systems.','',
        '[Frozen protocol](qwen_expanded_agreement_protocol.md) · [Plan](../results/qwen_expanded_agreement_plan.json) · [Full results](../results/qwen_expanded_agreement_results.json)','',
        '`python src/summarize_qwen_expanded_agreement.py --run-root runs/private/qwen_expanded_agreement_v1 --baseline-root runs/private/expanded_ai_agreement_v1`']
    document.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps({'runs':[{k:r[k] for k in ['variant','agreement_macro_f1','invalid_outputs','mean_seconds_per_message']} for r in runs], 'paired':paired},indent=2))


if __name__=='__main__':main()
