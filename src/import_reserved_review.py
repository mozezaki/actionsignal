"""Import human decisions and explicitly preserve reserved source-group overlap holds."""
import argparse
from collections import Counter
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
from import_fresh_real_review import validate

ROOT=Path(__file__).resolve().parents[1]
DEFAULT_SOURCE=ROOT/'data/private/unflagged_reserved_review_v2/candidates.jsonl'
DEFAULT_HOLDS=ROOT/'data/private/real_scale_pool_v1/followup_002/reserved_group_holds/reserved_holds.jsonl'


def preserve_holds(decisions,holds):
    by_id={h['id']:h for h in holds}
    if len(by_id)!=len(holds):raise ValueError('Duplicate hold ID')
    result=[]
    for row in decisions:
        hold=by_id.get(row['id'])
        if hold is None or type(hold.get('independent_test_hold')) is not bool:
            raise ValueError('Missing or invalid source hold')
        if hold.get('independent_test_approved') is not False:
            raise ValueError('Hold sidecar cannot authorize final evaluation')
        item=dict(row,independent_test_hold=hold['independent_test_hold'],
                  independent_test_hold_reason=hold.get('hold_reason'),
                  independent_test_approved=False,final_test_approved=False,
                  source_group=hold['source_group'])
        if hold['independent_test_hold'] and item['human_label_provided']:
            item['annotation_status']='human_reviewed_overlap_hold'
        for flag in ['human_approved','training_eligible','generation_input_allowed','public_release_approved']:
            if item.get(flag) is not False:raise ValueError('Unexpected approval promotion')
        result.append(item)
    return result


def sha(raw):return hashlib.sha256(raw).hexdigest()


def main():
    p=argparse.ArgumentParser();p.add_argument('--csv',type=Path,required=True)
    p.add_argument('--source',type=Path,default=DEFAULT_SOURCE);p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    if args.out.exists():raise FileExistsError('Preserve existing import')
    prepared=json.loads((ROOT/'results/reserved_review_v2_preparation.json').read_text(encoding='utf-8'))
    source=args.source.read_bytes();holds_bytes=DEFAULT_HOLDS.read_bytes();csv_bytes=args.csv.read_bytes()
    if sha(source) not in {prepared['review_source_sha256'],prepared['parent_sha256']}:
        raise ValueError('Unrecognized reserved source snapshot')
    if sha(holds_bytes)!=prepared['hold_sidecar_sha256']:raise ValueError('Hold sidecar changed; re-audit required')
    holds=[json.loads(s) for s in holds_bytes.decode('utf-8').splitlines()]
    rows=preserve_holds(validate(source,csv_bytes),holds)
    timestamp=datetime.now(timezone.utc).isoformat()
    for row in rows:row['imported_at']=timestamp
    args.out.mkdir(parents=True)
    (args.out/'decisions.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),encoding='utf-8')
    summary=dict(imported_decisions=len(rows),human_labels=dict(Counter(r['label'] for r in rows if r['label'])),
        overlap_held_decisions=sum(r['independent_test_hold'] for r in rows),
        reviewer_deferred=sum(r['review_decision']=='hold' for r in rows),
        excluded=sum(r['review_decision']=='exclude' for r in rows),
        assigned_to_final_test=0,training_eligible=0,public_release_approved=0,
        source_sha256=sha(source),csv_sha256=sha(csv_bytes),hold_sidecar_sha256=sha(holds_bytes),
        reviewer_identity='self_reported_not_independently_verified')
    (args.out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
