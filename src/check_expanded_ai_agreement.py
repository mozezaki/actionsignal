"""Verify public AI-reference agreement arithmetic without private data or model loading."""
import hashlib
import json
import math
import statistics
from pathlib import Path
from summarize_expanded_ai_agreement import matrix_metrics

ROOT=Path(__file__).resolve().parents[1]


def read(name):return json.loads((ROOT/'results'/name).read_text(encoding='utf-8'))


def check_hash(relative,expected):
    raw=(ROOT/relative).read_bytes()
    assert expected in [hashlib.sha256(raw).hexdigest(),hashlib.sha256(raw.replace(b'\r\n',b'\n')).hexdigest()],relative


def main():
    plan=read('expanded_ai_agreement_plan.json');report=read('expanded_ai_agreement_results.json')
    execution=read('expanded_ai_execution_contract.json');inventory=read('real_inventory_review_followup_002.json')
    groups=read('real_working_group_audit_followup002.json');legacy=read('matched1200_experiment_plan.json')
    assert not plan['final_test'] and not plan['independent_human_gold']
    assert not report['final_test'] and not report['independent_human_gold']
    assert plan['reference_rows']==report['reference_rows']==sum(plan['reference_labels'].values())
    assert plan['reference_labels']==report['reference_labels'] and plan['reference_sources']==report['reference_sources']
    assert sum(plan['reference_sources'].values())==plan['reference_rows']
    assert plan['reference_rows']+plan['retained_assistant_rows_excluded_by_overlap']==inventory['retained_label_origins']['assistant_full_text_review']
    assert plan['inventory_sha256']==inventory['updated_inventory_sha256']==groups['input_sha256']
    assert plan['arm_sha256']==legacy['arm_sha256'] and plan['seeds']==legacy['seeds']
    assert plan['comparison_groups']==report['comparison_groups']<=groups['conservative_split_groups']
    assert not plan['reserved_body_files_opened'] and not plan['training_or_test_flags_changed']
    check_hash('results/real_working_group_audit_followup002.json',plan['group_audit_sha256'])
    check_hash('src/prepare_expanded_ai_agreement.py',plan['runner_sha256'])
    check_hash('src/train_gliclass.py',plan['model_input_code_sha256'])
    check_hash('src/run_expanded_ai_agreement.py',execution['runner_sha256'])
    check_hash('src/summarize_expanded_ai_agreement.py',report['summarizer_sha256'])
    check_hash('results/expanded_ai_agreement_plan.json',report['plan_sha256'])
    check_hash('results/expanded_ai_execution_contract.json',report['execution_contract_sha256'])
    assert execution['plan_sha256']==report['plan_sha256']
    assert execution['reference_sha256']==plan['reference_sha256']
    assert not execution['final_test'] and not execution['independent_human_gold']
    expected={(m,a,s) for m in ['tfidf','gliclass'] for a in ['general','targeted'] for s in plan['seeds']}
    assert len(report['runs'])==plan['planned_runs']==12
    assert {(r['model'],r['arm'],r['seed']) for r in report['runs']}==expected
    assert {(c['arm'],c['seed']) for c in plan['checkpoints']}=={(a,s) for a in ['general','targeted'] for s in plan['seeds']}
    for run in report['runs']:
        calc=matrix_metrics(run['confusion_matrix'])
        assert calc['rows']==run['rows']==plan['reference_rows'] and run['historical_control_reproduced']
        assert calc['invalid_outputs']==run['invalid_outputs']
        for key in ['agreement_macro_f1','agreement_accuracy']:
            assert math.isclose(calc[key],run[key],abs_tol=1e-12)
        for label,values in calc['per_class'].items():
            assert values['support']==plan['reference_labels'][label]
            for key,value in values.items():assert math.isclose(value,run['per_class'][label][key],abs_tol=1e-12)
        assert sum(s['rows'] for s in run['source_slices'].values())==run['rows']
        assert sum(s['rows'] for s in run['truncation_slices'].values())==run['rows']
        assert run['truncated_rows']==run['truncation_slices'].get('True',{}).get('rows',0)
        for source,s in run['source_slices'].items():assert s['rows']==plan['reference_sources'][source]
        for s in list(run['source_slices'].values())+list(run['truncation_slices'].values()):
            assert math.isclose(matrix_metrics(s['confusion_matrix'])['agreement_macro_f1'],s['agreement_macro_f1'],abs_tol=1e-12)
    for model in ['tfidf','gliclass']:
        for arm in ['general','targeted']:
            selected=[r for r in report['runs'] if (r['model'],r['arm'])==(model,arm)]
            vals=[r['agreement_macro_f1'] for r in selected];summary=report['summaries'][model][arm]
            assert math.isclose(statistics.mean(vals),summary['mean_agreement_macro_f1'],abs_tol=1e-12)
            assert math.isclose(statistics.stdev(vals),summary['sample_sd'],abs_tol=1e-12)
            assert math.isclose(statistics.mean(r['per_class']['urgent']['recall'] for r in selected),summary['mean_urgent_recall'],abs_tol=1e-12)
    assert report['bootstrap']==plan['uncertainty']
    assert len(report['paired_targeted_minus_general'])==6
    for paired in report['paired_targeted_minus_general']:
        values={r['arm']:r['agreement_macro_f1'] for r in report['runs'] if r['model']==paired['model'] and r['seed']==paired['seed']}
        assert math.isclose(values['targeted']-values['general'],paired['point_difference'],abs_tol=1e-12)
        lo,hi=paired['percentile_95_interval'];assert -1<=lo<=hi<=1
    print('Validated all 12 AI-reference agreement runs, fixed provenance, class/slice arithmetic, seed summaries and paired differences. No human-gold claim.')


if __name__=='__main__':main()
