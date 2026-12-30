"""Audit a private Library text representation; never claim original-byte verification."""
import csv
import hashlib
import io
import json
from collections import Counter
from pathlib import Path
from audit_email_candidates import audit
from audit_final_families import flags
from prepare_fresh_real_review import signature, linked

ROOT=Path(__file__).resolve().parents[1]


def main():
    folder=ROOT/'data/private/dot_email_intake_v1'
    raw=(folder/'library_text_snapshot.csv').read_bytes()
    report=audit(raw);provenance=json.loads((folder/'provenance.json').read_text())
    rows=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
    previous={
        'historical_development':'data/private/development36_adjudicated_v1.jsonl',
        'pending_human38':'data/private/final_review_round1.jsonl',
        'provisional_ai7':'data/private/additional_real_ai_review_v1/reviewed.jsonl',
        'reserved_public60':'data/private/fresh_public_review_v1/candidates.jsonl'}
    signatures={};hashes={}
    for source,path in previous.items():
        content=(ROOT/path).read_bytes();hashes[source]=hashlib.sha256(content).hexdigest()
        signatures[source]=[(r['id'],signature(r)) for r in map(json.loads,content.decode('utf-8').splitlines())]
    overlap_path=folder/'overlap_review_v1.json'
    overlap_review={r['id']:r for r in json.loads(overlap_path.read_text())} if overlap_path.exists() else {}
    private=[];cross_counts=Counter();privacy_counts=Counter();family_counts=Counter(r['family_id'] for r in rows)
    for row in rows:
        sig=signature(row)
        matches={source:[identity for identity,other in values if linked(sig,other)] for source,values in signatures.items()}
        matches={source:values for source,values in matches.items() if values}
        for source in matches:cross_counts[source]+=1
        found=flags(row);privacy_counts.update(found)
        private.append(dict(id=row['id'],possible_cross_source_matches=matches,screening_flags=found,
            source_family_id=row['family_id'],source_family_size=family_counts[row['family_id']],
            assistant_semantic_review=row['id'] in provenance['semantic_exposure_ids'],
            dot_ai_reviewed=True,human_approved=False,training_eligible=False,generation_input_allowed=False,
            split='unassigned',timestamp_verification='source_claim_only',
            manual_scope_hold='same-day cancellation policy pending' if row['id']=='ASE-003' or overlap_review.get(row['id'],{}).get('cancellation_policy_hold') else None,
            context_omission_flag=overlap_review.get(row['id'],{}).get('context_omission_flag',False),
            family_link_review_status=overlap_review.get(row['id'],{}).get('review_status')))
    report['parsed_text_snapshot_sha256']=report.pop('source_sha256')
    report.update(stage='dot_candidate_parsed_text_audit_not_import',original_bytes_verified=False,
        receipt_timestamp_basis_counts=dict(Counter(r['timestamp_basis'] for r in rows)),
        receipt_timestamps_independently_verified=0,
        possible_overlap_rows_by_source=dict(cross_counts),privacy_scope_flag_counts=dict(privacy_counts),
        rows_in_repeated_source_families=sum(n for n in family_counts.values() if n>1),
        families_with_multiple_rows=sum(n>1 for n in family_counts.values()),
        rows_with_any_cross_source_match=sum(bool(r['possible_cross_source_matches']) for r in private),
        known_pending_cancellation_policy_rows=sum(bool(r['manual_scope_hold']) for r in private),assistant_semantically_viewed_rows=len(provenance['semantic_exposure_ids']),
        prior_snapshot_sha256=hashes,runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    report['limitations'] = [item for item in report['limitations'] if not item.startswith('Does not compare against')]
    report['limitations'] += [
        'Source is complete Library parsed text, not verified original bytes. Digest identifies only this representation.',
        'Gmail internal-date attribution is an unverified source claim; no mailbox timestamp evidence was supplied here.',
        'Automated matches include subjects and masked character shingles; they are suggestions, not confirmed duplicates.',
        'Reserved public60 compared programmatically only; nine private reserved candidates were not read.',
        'No unlinked row is proven independent. Source family IDs also need verification.',
        'Source notes say whitespace normalized and footers/quoted history omitted; not guaranteed full original messages.',
        'All99 were screened by Dot AI. Assistant exposure count comes from the private ledger; no human review is implied.']
    (folder/'audit_details.json').write_text(json.dumps(private,indent=2)+'\n')
    (folder/'audit_summary.json').write_text(json.dumps(report,indent=2)+'\n')
    (ROOT/'results/dot_email_candidate_audit.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
