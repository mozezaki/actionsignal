"""Record assistant review of already-flagged overlap pairs; not human approval."""
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
REVIEWED=['ASE-018','ASE-019','ASE-024','ASE-040','ASE-045','ASE-049','ASE-053','ASE-055','ASE-060','ASE-062','ASE-063','ASE-064','ASE-088','ASE-094','ASE-095']


def main():
    folder=ROOT/'data/private/dot_email_intake_v1';out=folder/'overlap_review_v1.json'
    if out.exists():raise FileExistsError('Preserve prior adjudication')
    details=json.loads((folder/'audit_details.json').read_text())
    flagged={r['id']:r for r in details if r['possible_cross_source_matches']}
    if set(flagged)!=set(REVIEWED):raise ValueError('Unexpected overlap candidates')
    records=[]
    for identity in REVIEWED:
        row=flagged[identity]
        records.append(dict(id=identity,reviewer_type='ai',review_status='assistant_reviewed_family_link',
            matches=row['possible_cross_source_matches'],decision='retain_family_link',
            reason='Substantially repeated core message content after redaction/formatting differences; not merely a generic matching subject.',
            original_mail_identity_verified=False,human_family_confirmed=False,
            independent_final_test_eligible=False if 'historical_development' in row['possible_cross_source_matches'] else None,
            cancellation_policy_hold=identity=='ASE-024',
            context_omission_flag=identity=='ASE-040',
            context_note='Earlier development representation includes quoted exact deadline and required completion instruction; new shortened representation omits that passage.' if identity=='ASE-040' else None,
            urgency_label_changed=False,training_eligible=False,generation_input_allowed=False))
    out.write_text(json.dumps(records,indent=2)+'\n')
    provenance_path=folder/'provenance.json';provenance=json.loads(provenance_path.read_text())
    provenance['semantic_exposure_ids']=sorted(set(provenance['semantic_exposure_ids'])|set(REVIEWED))
    provenance['exposure_reason']='Initial five-row preview plus fifteen flagged overlap candidates reviewed against earlier project representations.'
    provenance_path.write_text(json.dumps(provenance,indent=2)+'\n')
    summary=dict(stage='assistant_overlap_review_not_human_gold',candidates_reviewed=15,family_links_retained=15,
        linked_to_historical_development=9,linked_to_other_prior_collections=6,
        urgency_labels_changed=0,human_approvals=0,assigned_to_final_test=0,
        source_claims_original_message_identity_verified=0,
        total_assistant_semantically_viewed_candidates=len(provenance['semantic_exposure_ids']),
        remaining_not_semantically_viewed_by_this_assistant=99-len(provenance['semantic_exposure_ids']),
        additional_cancellation_policy_holds=1,total_known_cancellation_policy_holds=2,
        context_omission_flags=1,private_review_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),
        limitations=['AI comparison confirms substantial shared content, not original mailbox identity or human labels.',
            'Nine development-linked candidates must not be counted as independent final-test examples.',
            'Other links require family grouping with prior collections before any evaluation partition.',
            'Remaining79 were not semantically read by this assistant, but all99 were already screened by Dot AI.',
            'Omitted quoted context was flagged, not silently restored from another representation.'])
    (ROOT/'results/dot_overlap_review.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
