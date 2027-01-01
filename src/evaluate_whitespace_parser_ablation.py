"""Exploratory replay of saved extraction outputs with whitespace-only quote matching."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

from audit_qwen_extraction_failures import ROOT, EVIDENCE_FIELDS, collapse_whitespace, digest, load
from evaluate_extraction_development import parse_facts
from action_policy import decide
from summarize_expanded_ai_agreement import from_predictions, bootstrap_difference

PLAN = ROOT/'results/qwen_whitespace_parser_plan.json'
REPORT = ROOT/'results/qwen_whitespace_parser_ablation.json'
PREDICTIONS = ROOT/'runs/private/qwen_expanded_agreement_v1/qwen3_extract/predictions.jsonl'
REFERENCES = ROOT/'data/private/expanded_ai_agreement_v1/references.jsonl'
OUT = ROOT/'runs/private/qwen_whitespace_parser_ablation_v1'
DEPENDENCIES = ['evaluate_extraction_development.py','action_policy.py',
                'audit_qwen_extraction_failures.py','summarize_expanded_ai_agreement.py',
                'evaluate_whitespace_parser_ablation.py']


def parse_whitespace_facts(raw, row):
    # Invalid JSON, types and other constraints are still checked by the frozen parser.
    try:
        facts = json.loads(raw.strip())
    except (ValueError, TypeError):
        return parse_facts(raw, row)
    if not isinstance(facts, dict):
        return parse_facts(raw, row)
    normalized = dict(facts)
    for key in EVIDENCE_FIELDS:
        if isinstance(normalized.get(key), str):
            normalized[key] = collapse_whitespace(normalized[key])
    context = dict(row, text=collapse_whitespace(row['text']),
                   subject=collapse_whitespace(row.get('subject') or ''))
    return parse_facts(json.dumps(normalized, ensure_ascii=False), context)


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--plan-only', action='store_true')
    mode.add_argument('--run', action='store_true')
    args = parser.parse_args()
    comparison = json.loads((ROOT/'results/qwen_expanded_agreement_results.json').read_text(encoding='utf-8'))
    strict = next(r for r in comparison['runs'] if r['variant']=='qwen3_extract')
    reference_plan = json.loads((ROOT/'results/qwen_expanded_agreement_plan.json').read_text(encoding='utf-8'))
    assert digest(PREDICTIONS) == strict['prediction_sha256']
    assert digest(REFERENCES) == reference_plan['reference_sha256']
    contract = dict(stage='posthoc_whitespace_parser_ablation',final_test=False,
        independent_human_gold=False, model_rerun=False,
        original_predictions_modified=False, reference_labels_modified=False,
        hypothesis='Whitespace-only evidence matching can reduce formatting rejections while leaving valid predictions unchanged.',
        intervention='Collapse Unicode whitespace to one ASCII space and strip edges in evidence and each separate source field; no case folding, Unicode normalization, paraphrase or retry.',
        motivation='Specified after observing strict results and the rejected-quote audit; not an independent confirmatory test.',
        prediction_sha256=digest(PREDICTIONS), reference_sha256=digest(REFERENCES),
        comparison_sha256=digest(ROOT/'results/qwen_expanded_agreement_results.json'),
        audit_sha256=digest(ROOT/'results/qwen_extraction_quote_audit.json'),
        code_sha256={name:digest(ROOT/'src'/name) for name in DEPENDENCIES},
        reference_rows=594, comparison_groups=135,
        bootstrap=dict(resamples=5000, seed=42, unit='comparison_group',interval='percentile_95'),
        constraints=['No change to trained checkpoints, prompts, raw responses, received_at, deadlines or original real labels.',
                     'All 468 formerly valid predictions must remain identical.',
                     'Report remaining invalid outputs and all three class metrics.',
                     'Never substitute the ablation result for the original fixed-protocol result.',
                     'AI-reference agreement and conditional bootstrap do not establish independent accuracy.'])
    if args.plan_only:
        if PLAN.exists():raise FileExistsError('Preserve existing plan')
        PLAN.write_text(json.dumps(contract,indent=2)+'\n',encoding='utf-8')
        print('Wrote post-hoc intervention contract before replay scoring.')
        return
    plan=json.loads(PLAN.read_text(encoding='utf-8'))
    assert plan==contract, 'Contract or inputs changed'
    if REPORT.exists() or OUT.exists():raise FileExistsError('Preserve completed or interrupted replay')
    rows=load(REFERENCES);old=load(PREDICTIONS)
    assert [r['id'] for r in rows]==[p['id'] for p in old]
    new=[];unchanged_valid=0;transitions=Counter()
    for row,prediction in zip(rows,old):
        error=None
        try:
            facts=parse_whitespace_facts(prediction['response'],row)
            label=decide(facts)
        except ValueError as exc:
            error=str(exc);label='invalid'
        if prediction['predicted_label']!='invalid':
            assert label==prediction['predicted_label'], 'Formerly valid decision changed'
            unchanged_valid+=1
        transitions[prediction['predicted_label']+' -> '+label]+=1
        new.append(dict(id=row['id'],reference_label=row['label'],comparison_group=row['comparison_group'],
                        predicted_label=label,parse_error=error))
    assert unchanged_valid==594-strict['invalid_outputs']==468
    import numpy as np
    groups=sorted({r['comparison_group'] for r in rows});assert len(groups)==135
    settings=plan['bootstrap'];rng=np.random.default_rng(settings['seed'])
    draws=rng.integers(0,len(groups),size=(settings['resamples'],len(groups)))
    weights=np.zeros((settings['resamples'],len(groups)),dtype=np.int64)
    np.add.at(weights,(np.arange(settings['resamples'])[:,None],draws),1)
    metrics=from_predictions(new)
    paired=bootstrap_difference(old,new,groups,weights)
    OUT.mkdir(parents=True)
    output=OUT/'predictions.jsonl'
    output.write_text(''.join(json.dumps(p,ensure_ascii=False)+'\n' for p in new),encoding='utf-8')
    report=dict(stage=plan['stage'], final_test=False, independent_human_gold=False,
        model_rerun=False, original_predictions_modified=False, reference_labels_modified=False,
        plan_sha256=digest(PLAN), strict_variant='qwen3_extract',
        reference_rows=len(rows),comparison_groups=len(groups),metrics=metrics,
        strict_agreement_macro_f1=strict['agreement_macro_f1'],
        strict_invalid_outputs=strict['invalid_outputs'],valid_predictions_preserved=unchanged_valid,
        transitions=dict(transitions),remaining_structural_errors=dict(Counter(p['parse_error'] for p in new if p['parse_error'])),
        paired_difference=paired, bootstrap=settings, prediction_sha256=digest(output),
        source_slices={s:from_predictions([p for r,p in zip(rows,new) if r['source']==s]) for s in reference_plan['reference_sources']},
        limitations=plan['constraints']+[plan['motivation'],'A literal normalized quote does not establish correct semantic interpretation.'])
    REPORT.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:report[k] for k in ['metrics','valid_predictions_preserved','transitions','remaining_structural_errors','paired_difference']},indent=2))


if __name__=='__main__':
    main()
