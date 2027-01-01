"""Check public review preparation without reading reserved message bodies."""
from check_expanded_ai_agreement import read,check_hash


def main():
    report=read('reserved_review_v2_preparation.json')
    holds=read('reserved_group_hold_followup002.json')
    audit=read('real_working_group_audit_followup002.json')
    check_hash('src/prepare_unflagged_reserved_review.py',report['runner_sha256'])
    check_hash('src/build_fresh_real_review.py',report['ui_template_sha256'])
    check_hash('results/reserved_group_hold_followup002.json',report['hold_report_sha256'])
    assert report['parent_sha256']==audit['reserved_candidate_sha256']
    assert report['hold_sidecar_sha256']==holds['sidecar_sha256']
    assert report['parent_rows']==holds['reserved_candidates']==60
    assert report['held_rows_omitted']==holds['group_held_candidates']==1
    assert report['review_rows']==holds['unflagged_not_independence_approved']==59
    assert sum(report['sources'].values())==59
    for key in ['labels_embedded','labels_assigned','training_rows_added','final_test_rows_added']:
        assert report[key]==0
    for key in ['reserved_bodies_semantically_read','private_nine_read','original_inputs_modified']:
        assert report[key] is False
    print('Validated 59 label-blind review candidates, one omitted overlap hold, no new labels or approvals.')


if __name__=='__main__':main()
