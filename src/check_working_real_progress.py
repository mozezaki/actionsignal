"""Check aggregate lineage without requiring or exposing private messages."""
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def load(name):
    return json.loads((ROOT/'results'/name).read_text(encoding='utf-8'))


def runner(report,name):
    actual=hashlib.sha256((ROOT/'src'/name).read_bytes()).hexdigest()
    # Git normalizes line endings; script hashes were recorded on their UTF-8 bytes.
    canonical=hashlib.sha256((ROOT/'src'/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()
    assert report['runner_sha256'] in [actual,canonical], name


def main():
    frozen=load('real_scale_provisional_inventory.json')
    follow=load('real_inventory_review_followup_001.json')
    selection=load('immediate_action_candidate_selection.json')
    review=load('real_candidate_review_immediate_001.json')
    working=load('real_working_inventory_v2.json')
    assert follow['input_sha256']==frozen['selected_sha256']
    assert follow['input_rows']-follow['newly_deferred']==follow['retained_rows']
    assert sum(follow['batch_decisions'].values())==follow['full_text_reviewed']
    assert sum(follow['retained_labels'].values())==follow['retained_rows']
    assert review['input_sha256']==selection['selected_sha256']
    assert selection['rows']==review['full_text_reviewed']+review['remaining_candidates']
    assert sum(review['retained_labels'].values())==review['decisions']['keep']
    assert sum(review['decisions'].values())==review['full_text_reviewed']
    assert working['base_sha256']==follow['updated_inventory_sha256']
    assert working['review_sha256']==review['reviewed_sha256']
    assert working['base_rows']==follow['retained_rows']
    assert working['added_retained_rows']==review['decisions']['keep']
    assert working['total_rows']==working['base_rows']+working['added_retained_rows']
    for label,count in working['labels'].items():
        assert count==follow['retained_labels'][label]+review['retained_labels'].get(label,0)
    assert sum(working['label_origins'].values())==working['total_rows']
    assert working['label_origins']['local_model_suggestion']==follow['retained_label_origins']['local_model_suggestion']
    for report in [follow,selection,review,working]:
        assert report['human_approved']==0
        assert report['training_rows_added']==0 and report['final_test_rows_added']==0
    for report,name in [(follow,'review_real_inventory_batch.py'),
                        (selection,'prepare_immediate_action_candidates.py'),
                        (review,'review_new_real_candidates.py'),
                        (working,'append_reviewed_real_candidates.py')]:
        runner(report,name)
    review2=load('real_candidate_review_immediate_002.json')
    working3=load('real_working_inventory_v3.json')
    assert review2['candidate_pool_rows']==review['remaining_candidates']
    assert review2['remaining_candidates']==0
    assert review['full_text_reviewed']+review2['full_text_reviewed']==selection['rows']
    assert sum(review2['decisions'].values())==review2['full_text_reviewed']
    assert sum(review2['retained_labels'].values())==review2['decisions']['keep']
    assert working3['base_sha256']==working['inventory_sha256']
    assert working3['review_sha256']==review2['reviewed_sha256']
    assert working3['base_rows']==working['total_rows']
    assert working3['added_retained_rows']==review2['decisions']['keep']
    assert working3['total_rows']==working3['base_rows']+working3['added_retained_rows']
    for label,count in working3['labels'].items():
        assert count==working['labels'][label]+review2['retained_labels'].get(label,0)
    assert sum(working3['label_origins'].values())==working3['total_rows']
    assert working3['label_origins']['local_model_suggestion']==working['label_origins']['local_model_suggestion']
    for report in [review2,working3]:
        assert report['human_approved']==0 and report['training_rows_added']==0 and report['final_test_rows_added']==0
    runner(review2,'review_new_real_candidates.py')
    runner(working3,'append_reviewed_real_candidates.py')
    repair=load('real_candidate_review_contact_repair_001.json')
    working4=load('real_working_inventory_v4.json')
    assert sum(repair['decisions'].values())==repair['full_text_reviewed']
    assert sum(repair['retained_labels'].values())==repair['decisions']['keep']
    assert working4['base_sha256']==working3['inventory_sha256']
    assert working4['review_sha256']==repair['reviewed_sha256']
    assert working4['base_rows']==working3['total_rows']
    assert working4['added_retained_rows']==repair['decisions']['keep']
    assert working4['total_rows']==working4['base_rows']+working4['added_retained_rows']
    for label,count in working4['labels'].items():
        assert count==working3['labels'][label]+repair['retained_labels'].get(label,0)
    assert sum(working4['label_origins'].values())==working4['total_rows']
    assert working4['label_origins']['local_model_suggestion']==working3['label_origins']['local_model_suggestion']
    for report in [repair,working4]:
        assert report['human_approved']==0 and report['training_rows_added']==0 and report['final_test_rows_added']==0
    runner(repair,'review_new_real_candidates.py')
    runner(working4,'append_reviewed_real_candidates.py')
    repair_selection=load('real_contact_repair_selection.json')
    repair_overlap=load('real_contact_repair_overlap.json')
    assert repair_selection['candidate_sha256']==repair['input_sha256']
    assert repair_selection['rows']==repair['full_text_reviewed']
    assert repair_overlap['review_sha256']==repair['reviewed_sha256']
    assert repair_overlap['base_sha256']==working3['inventory_sha256']
    assert repair_overlap['repaired_kept_rows']==working4['added_retained_rows']
    assert repair_overlap['links']==0 and not repair_overlap['reserved_semantic_review']
    runner(repair_selection,'repair_real_contact_exclusions.py')
    runner(repair_overlap,'audit_repaired_real_overlap.py')
    follow2=load('real_inventory_review_followup_002.json')
    assert follow2['input_sha256']==working4['inventory_sha256']
    assert follow2['input_rows']==working4['total_rows']
    assert follow2['input_rows']-follow2['newly_deferred']==follow2['retained_rows']
    assert sum(follow2['batch_decisions'].values())==follow2['full_text_reviewed']
    assert sum(follow2['transitions'].values())==follow2['full_text_reviewed']
    assert sum(follow2['batch_labels'].values())==follow2['batch_decisions']['keep']
    assert follow2['newly_deferred']==sum(follow2['batch_decisions'].get(k,0) for k in ['hold','exclude'])
    assert sum(follow2['retained_labels'].values())==follow2['retained_rows']
    assert sum(follow2['retained_label_origins'].values())==follow2['retained_rows']
    for label,count in follow2['retained_labels'].items():
        removed=sum(n for transition,n in follow2['transitions'].items() if transition.split(' -> ')[0]==label)
        assert count==working4['labels'][label]-removed+follow2['batch_labels'].get(label,0)
    assert follow2['label_changes']==sum(n for transition,n in follow2['transitions'].items()
        if transition.split(' -> ')[1] in ['urgent','non_urgent','unclear']
        and len(set(transition.split(' -> ')))==2)
    origins=follow2['retained_label_origins'];old=working4['label_origins']
    assert origins['assistant_full_text_review']==old['assistant_full_text_review']+follow2['batch_decisions']['keep']
    assert origins['local_model_suggestion']==old['local_model_suggestion']-follow2['full_text_reviewed']
    assert follow2['human_approved']==0 and follow2['training_rows_added']==0 and follow2['final_test_rows_added']==0
    runner(follow2,'review_real_inventory_batch.py')
    groups=load('real_working_group_audit_followup002.json')
    holds=load('reserved_group_hold_followup002.json')
    assert groups['input_sha256']==follow2['updated_inventory_sha256']
    assert groups['rows']==follow2['retained_rows'] and groups['labels']==follow2['retained_labels']
    assert sum(int(size)*count for size,count in groups['group_size_histogram'].items())==groups['rows']
    assert sum(groups['group_size_histogram'].values())==groups['conservative_split_groups']
    assert groups['conservative_split_groups']<=groups['source_groups']<=groups['rows']
    assert groups['largest_group']==max(map(int,groups['group_size_histogram']))
    assert all(0<n<=groups['conservative_split_groups'] for n in groups['groups_with_each_label'].values())
    assert sum(groups['urgent_count_by_source'].values())==groups['labels']['urgent']
    assert groups['development_exposed_rows']==groups['rows'] and groups['human_approved_rows']==0
    assert not groups['split_assigned'] and groups['training_rows_added']==groups['final_test_rows_added']==0
    assert groups['direct_reserved_linked_rows']<=groups['propagated_reserved_hold_rows']<=groups['rows']
    assert holds['source_records_sha256']==groups['reserved_source_records_sha256']
    assert holds['development_rows_in_linked_groups']==groups['propagated_reserved_hold_rows']
    assert holds['group_held_candidates']+holds['unflagged_not_independence_approved']==holds['reserved_candidates']==60
    assert holds['directly_flagged_candidates']<=holds['group_held_candidates']
    assert holds['independent_test_approved']==0 and not holds['original_reserved_inputs_modified']
    group_bytes=(ROOT/'results/real_working_group_audit_followup002.json').read_bytes()
    assert holds['group_audit_sha256'] in [hashlib.sha256(group_bytes).hexdigest(),hashlib.sha256(group_bytes.replace(b'\r\n',b'\n')).hexdigest()]
    for report,name in [(groups,'audit_working_real_groups.py'),(holds,'propagate_reserved_group_holds.py')]:
        assert not report['reserved_semantic_review'] and not report['private_nine_read']
        runner(report,name)
    follow3=load('real_inventory_review_followup_003.json')
    inherited=load('real_inherited_groups_followup003.json')
    assert follow3['input_sha256']==follow2['updated_inventory_sha256']==inherited['previous_sha256']
    assert follow3['updated_inventory_sha256']==inherited['current_sha256']
    assert follow3['input_rows']==follow2['retained_rows']
    assert follow3['input_rows']-follow3['newly_deferred']==follow3['retained_rows']==inherited['rows']
    assert sum(follow3['batch_decisions'].values())==sum(follow3['transitions'].values())==follow3['full_text_reviewed']
    assert sum(follow3['batch_labels'].values())==follow3['batch_decisions']['keep']
    assert follow3['newly_deferred']==sum(follow3['batch_decisions'].get(k,0) for k in ['hold','exclude'])
    assert sum(follow3['retained_labels'].values())==sum(follow3['retained_label_origins'].values())==follow3['retained_rows']
    assert follow3['retained_labels']==inherited['labels']
    for label,count in follow3['retained_labels'].items():
        removed=sum(n for transition,n in follow3['transitions'].items() if transition.split(' -> ')[0]==label)
        assert count==follow2['retained_labels'][label]-removed+follow3['batch_labels'].get(label,0)
    assert follow3['label_changes']==sum(n for transition,n in follow3['transitions'].items()
        if transition.split(' -> ')[1] in ['urgent','non_urgent','unclear'] and len(set(transition.split(' -> ')))==2)
    origins=follow3['retained_label_origins'];old=follow2['retained_label_origins']
    assert origins['assistant_full_text_review']==old['assistant_full_text_review']+follow3['batch_decisions']['keep']
    assert origins['local_model_suggestion']==old['local_model_suggestion']-follow3['full_text_reviewed']
    assert follow3['human_approved']==follow3['training_rows_added']==follow3['final_test_rows_added']==0
    assert inherited['conservative_split_groups']<=groups['conservative_split_groups']
    assert inherited['inherited_reserved_hold_rows']<=groups['propagated_reserved_hold_rows']
    assert inherited['source_context_unchanged'] and not inherited['reserved_bodies_read']
    assert not inherited['new_similarity_scan'] and not inherited['split_assigned'] and inherited['final_test_rows_added']==0
    runner(follow3,'review_real_inventory_batch.py');runner(inherited,'audit_reviewed_subset.py')
    print('Validated frozen-to-working real inventory lineage, counts, review provenance, inherited holds and no gold/training/test promotion.')


if __name__=='__main__':
    main()
