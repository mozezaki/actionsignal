"""Check public quote-audit and exploratory parser-replay arithmetic."""
import math
from check_expanded_ai_agreement import read, check_hash
from summarize_expanded_ai_agreement import matrix_metrics


def main():
    audit=read('qwen_extraction_quote_audit.json')
    plan=read('qwen_whitespace_parser_plan.json')
    report=read('qwen_whitespace_parser_ablation.json')
    comparison=read('qwen_expanded_agreement_results.json')
    strict=next(r for r in comparison['runs'] if r['variant']=='qwen3_extract')
    for item in [audit,plan,report]:
        assert item['final_test'] is False and item['independent_human_gold'] is False
        assert item['model_rerun'] is False and item['reference_labels_modified'] is False
    assert audit['predictions_modified'] is False and audit['parser_modified'] is False and audit['rescored'] is False
    assert report['original_predictions_modified'] is False and plan['original_predictions_modified'] is False
    check_hash('src/audit_qwen_extraction_failures.py',audit['runner_sha256'])
    check_hash('results/qwen_expanded_agreement_results.json',audit['comparison_sha256'])
    check_hash('results/qwen_expanded_agreement_results.json',plan['comparison_sha256'])
    check_hash('results/qwen_extraction_quote_audit.json',plan['audit_sha256'])
    check_hash('results/qwen_whitespace_parser_plan.json',report['plan_sha256'])
    for name,sha in plan['code_sha256'].items():check_hash('src/'+name,sha)
    assert audit['prediction_sha256']==plan['prediction_sha256']==strict['prediction_sha256']
    assert audit['reference_sha256']==plan['reference_sha256']
    assert audit['invalid_outputs']==report['strict_invalid_outputs']==strict['invalid_outputs']==126
    assert audit['structural_errors']==strict['structural_errors']
    assert sum(audit['row_categories'].values())==audit['quote_rejection_rows']==122
    assert all(sum(counts.values())==122 for counts in audit['field_categories'].values())
    assert plan['reference_rows']==report['reference_rows']==audit['reference_rows']==594
    assert plan['comparison_groups']==report['comparison_groups']==135
    calc=matrix_metrics(report['metrics']['confusion_matrix'])
    for key in ['rows','invalid_outputs','agreement_macro_f1','agreement_accuracy']:
        assert math.isclose(calc[key],report['metrics'][key],abs_tol=1e-12)
    for label,values in calc['per_class'].items():
        for key,value in values.items():assert math.isclose(value,report['metrics']['per_class'][label][key],abs_tol=1e-12)
    assert sum(report['remaining_structural_errors'].values())==report['metrics']['invalid_outputs']
    transitions=report['transitions']
    assert sum(transitions.values())==594
    preserved=0
    for name,count in transitions.items():
        before,after=name.split(' -> ')
        if before!='invalid':
            assert before==after
            preserved+=count
    assert preserved==report['valid_predictions_preserved']==468
    assert sum(n for k,n in transitions.items() if k.startswith('invalid -> '))==126
    assert transitions['invalid -> invalid']==report['metrics']['invalid_outputs']
    assert report['strict_agreement_macro_f1']==strict['agreement_macro_f1']
    paired=report['paired_difference']
    assert math.isclose(paired['point_difference'],report['metrics']['agreement_macro_f1']-strict['agreement_macro_f1'],abs_tol=1e-12)
    low,high=paired['percentile_95_interval'];assert -1<=low<=high<=1
    assert report['bootstrap']==plan['bootstrap']
    assert sum(s['rows'] for s in report['source_slices'].values())==594
    print('Validated quote-format audit and separate post-hoc whitespace replay; original comparison unchanged.')


if __name__=='__main__':main()
