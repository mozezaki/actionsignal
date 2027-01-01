"""Validate public expansion aggregates without opening real message text."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(name):return json.loads((ROOT/'results'/name).read_text(encoding='utf-8'))
def check():
    selection=read('real_scale_pool_selection.json');screen=read('real_scale_label_screen.json');family=read('real_scale_family_audit.json')
    quality=read('real_scale_annotation_quality.json');focus=read('real_scale_urgency_review.json');inventory=read('real_scale_provisional_inventory.json')
    desktop=read('desktop_enron_completed_review_20270101.json');synthetic=read('synthetic_extension_600.json')
    urgent=read('real_scale_urgent_prediction_review.json')
    assert selection['selected']==screen['real_source_rows']==family['rows']==inventory['source_pool_rows']==3000
    assert sum(screen['model_decisions'].values())==3000
    assert sum(screen['provisional_keep_labels'].values())==screen['model_decisions']['keep']
    assert sum(screen['review_queues'].values())==3000
    assert sum(inventory['labels'].values())==sum(inventory['label_origins'].values())==sum(inventory['sources'].values())==inventory['provisional_real_representatives']
    assert inventory['provisional_real_representatives']+sum(inventory['excluded_or_deferred'].values())==3000
    assert inventory['target_count_met']==(inventory['provisional_real_representatives']>=2000)
    assert family['singleton_components']+family['repeated_components']==family['similarity_components']
    assert family['singleton_components']+family['rows_in_repeated_components']==3000
    assert sum(quality['decisions'].values())==sum(quality['source_counts'].values())==quality['full_text_rows']==120
    assert sum(quality['labels'].values())==quality['decisions']['keep']
    assert quality['label_matches']<=quality['both_keep_rows']<=120
    assert abs(quality['label_matches']/quality['both_keep_rows']-quality['label_agreement_fraction'])<1e-12
    assert sum(quality['confusion_counts'].values())==quality['both_keep_rows']
    assert sum(focus['decisions'].values())==focus['full_text_rows']==88
    assert sum(focus['labels'].values())==focus['decisions']['keep']
    assert sum(urgent['decisions'].values())==urgent['full_text_rows']==21
    assert sum(urgent['labels'].values())==urgent['decisions']['keep']==20
    assert desktop['total_fully_read']+desktop['family_screen_exclusions_not_semantically_reviewed']==desktop['shortlist_rows']==270
    assert desktop['total_provisional_label_rows']+desktop['total_semantic_exclusions']+desktop['additional_policy_holds']==desktop['total_fully_read']
    assert sum(synthetic['labels'].values())==sum(synthetic['languages'].values())==sum(synthetic['domains'].values())==synthetic['rows']==600
    assert synthetic['scenario_families']==50 and not synthetic['frozen_experiment_changed']
    for report in [screen,quality,focus,inventory,desktop,synthetic]:assert report['human_approved']==0
    runners={'prepare_real_scale_pool.py':selection,'audit_real_scale_labels.py':screen,'audit_real_scale_families.py':family,'record_real_scale_quality_review.py':quality,'record_focused_real_review.py':focus,'record_model_urgent_review.py':urgent,'finalize_real_scale_inventory.py':inventory,'record_remaining_desktop_review.py':desktop,'build_synthetic_extension_600.py':synthetic}
    for name,report in runners.items():assert hashlib.sha256((ROOT/'src'/name).read_bytes()).hexdigest()==report['runner_sha256'],name
    assert selection['candidate_sha256']==screen['candidate_sha256']==family['candidate_sha256']
    print('Validated real expansion counts, AI provenance, annotation agreement, family totals, synthetic extension, and runner hashes.')
if __name__=='__main__':check()
