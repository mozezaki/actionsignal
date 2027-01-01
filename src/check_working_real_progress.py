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
    print('Validated frozen-to-working real inventory lineage, counts, review provenance, and no gold/training/test promotion.')


if __name__=='__main__':
    main()
