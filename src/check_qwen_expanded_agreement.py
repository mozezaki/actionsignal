"""Check public Qwen agreement evidence without loading models or private messages."""
import math
from check_expanded_ai_agreement import read, check_hash
from summarize_expanded_ai_agreement import matrix_metrics


def main():
    plan = read('qwen_expanded_agreement_plan.json')
    report = read('qwen_expanded_agreement_results.json')
    baseline = read('expanded_ai_agreement_results.json')
    for item in [plan, report]:
        assert item['final_test'] is False and item['independent_human_gold'] is False
    check_hash('results/qwen_expanded_agreement_plan.json', report['plan_sha256'])
    check_hash('results/expanded_ai_agreement_results.json', report['baseline_result_sha256'])
    check_hash('src/summarize_qwen_expanded_agreement.py', report['summarizer_sha256'])
    for name, sha in plan['code_sha256'].items():
        check_hash('src/' + name, sha)
    for key in ['reference_rows', 'reference_labels', 'reference_sources', 'comparison_groups']:
        assert plan[key] == report[key] == baseline[key]
    assert report['parser_policy_replay_verified'] is True
    assert len(report['runs']) == len(plan['variants']) == 4
    assert {r['variant'] for r in report['runs']} == set(plan['variants'])
    scores = {}
    for run in report['runs']:
        settings = plan['variants'][run['variant']]
        assert run['model'] == settings['model'] and run['revision'] == settings['revision']
        calc = matrix_metrics(run['confusion_matrix'])
        assert calc['rows'] == run['rows'] == plan['reference_rows']
        assert calc['invalid_outputs'] == run['invalid_outputs'] == sum(run['structural_errors'].values())
        for key in ['agreement_macro_f1', 'agreement_accuracy']:
            assert math.isclose(calc[key], run[key], abs_tol=1e-12)
        for label, values in calc['per_class'].items():
            assert values['support'] == plan['reference_labels'][label]
            for key, value in values.items():
                assert math.isclose(value, run['per_class'][label][key], abs_tol=1e-12)
        assert run['truncated_rows'] == 0 and run['max_input_tokens_observed'] <= 8192
        assert 0 < run['mean_output_tokens'] <= settings['max_new_tokens']
        if settings['historical_control_required']:
            assert run['historical_control_labels_reproduced'] is True
        else:
            assert run['historical_control_labels_reproduced'] is None
        assert sum(s['rows'] for s in run['source_slices'].values()) == run['rows']
        for source, sliced in run['source_slices'].items():
            assert sliced['rows'] == plan['reference_sources'][source]
            assert math.isclose(matrix_metrics(sliced['confusion_matrix'])['agreement_macro_f1'],
                                sliced['agreement_macro_f1'], abs_tol=1e-12)
        scores[run['variant']] = run['agreement_macro_f1']
    for run in baseline['runs']:
        scores[f"{run['model']}_{run['arm']}_seed{run['seed']}"] = run['agreement_macro_f1']
    expected = {('qwen3_three', 'qwen3_zero'), ('qwen3_extract', 'qwen3_three'),
                ('qwen35_zero', 'qwen3_zero')}
    expected.update(('qwen3_three', f'gliclass_{arm}_seed{seed}')
                    for arm in ['general', 'targeted'] for seed in [42, 123, 2026])
    assert len(report['paired_comparisons']) == len(expected)
    assert {tuple(p['comparison'].split(' minus ')) for p in report['paired_comparisons']} == expected
    for paired in report['paired_comparisons']:
        left, right = paired['comparison'].split(' minus ')
        assert math.isclose(scores[left] - scores[right], paired['point_difference'], abs_tol=1e-12)
        lo, hi = paired['percentile_95_interval']
        assert -1 <= lo <= hi <= 1
    assert report['bootstrap'] == plan['bootstrap']
    print('Validated four Qwen AI-reference runs, class metrics, provenance and nine paired comparisons.')


if __name__ == '__main__':
    main()
