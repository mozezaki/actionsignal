"""Create private reserved-candidate hold sidecars using IDs and group metadata only."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def derive_holds(records,direct_ids):
    if len({r['id'] for r in records})!=len(records):raise ValueError('Duplicate reserved IDs')
    if not direct_ids<={r['id'] for r in records}:raise ValueError('Unknown linked reserved ID')
    def group(row):
        if row.get('source_contributor'):return 'nus:'+row['source_contributor']
        if row.get('source_mailbox'):return 'enron:'+row['source_mailbox']
        raise ValueError('Missing reserved source-group metadata')
    groups={r['id']:group(r) for r in records}
    blocked={groups[i] for i in direct_ids}
    return [dict(id=r['id'],source_group=groups[r['id']],direct_similarity_flag=r['id'] in direct_ids,
                 independent_test_hold=groups[r['id']] in blocked,
                 hold_reason='Potential development overlap in same source group' if groups[r['id']] in blocked else None,
                 independent_test_approved=False,assistant_semantic_review=False) for r in records]


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--audit',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    public=ROOT/'results/reserved_group_hold_followup002.json'
    if args.out.exists() or public.exists():raise FileExistsError('Preserve prior hold evidence')
    records_path=ROOT/'data/private/fresh_public_review_v1/source_records.jsonl'
    # Project only metadata before any processing. No reserved text is output or classified.
    records=[{k:r.get(k) for k in ['id','source_contributor','source_mailbox']}
             for r in map(json.loads,records_path.read_text(encoding='utf-8').splitlines())]
    audit=json.loads((args.audit/'summary.json').read_text(encoding='utf-8'))
    if digest(records_path)!=audit['reserved_source_records_sha256']:raise ValueError('Reserved source changed')
    links=[json.loads(s) for s in (args.audit/'reserved_links.jsonl').read_text(encoding='utf-8').splitlines()]
    direct={r['reserved_id'] for r in links}
    holds=derive_holds(records,direct)
    args.out.mkdir(parents=True)
    target=args.out/'reserved_holds.jsonl'
    target.write_text(''.join(json.dumps(r)+'\n' for r in holds),encoding='utf-8')
    held=[r for r in holds if r['independent_test_hold']]
    report=dict(reserved_candidates=len(holds),directly_flagged_candidates=len(direct),
        held_source_groups=len({r['source_group'] for r in held}),group_held_candidates=len(held),
        unflagged_not_independence_approved=len(holds)-len(held),independent_test_approved=0,
        source_group_overlap_with_development_rows=audit['source_group_overlap_rows'],
        development_rows_in_linked_groups=audit['propagated_reserved_hold_rows'],
        original_reserved_inputs_modified=False,reserved_semantic_review=False,private_nine_read=False,
        group_audit_sha256=digest(args.audit/'summary.json'),source_records_sha256=digest(records_path),
        sidecar_sha256=digest(target),runner_sha256=digest(Path(__file__)),
        limitations=['A similarity flag is a conservative hold, not proof of a semantic duplicate.',
            'All candidates sharing the flagged reserved source contributor/mailbox are held together.',
            'Unflagged candidates still require label, receipt, privacy and semantic-family review before any independent-test claim.',
            'Source reservations remain intact; only a separate eligibility sidecar is created.'])
    for path in [args.out/'summary.json',public]:path.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
