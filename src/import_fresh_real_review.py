"""Validate a fresh-public human review CSV without approving final evaluation splits."""
import argparse
import csv
import hashlib
import io
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

FIELDS=['id','label','privacy_checked','subject','text','note','received_at','source_sha256','reviewer','review_schema']
LABELS={'urgent','non_urgent','unclear'}


def decode_cell(value, original=None):
    """Undo known export escaping only when source text resolves the ambiguity."""
    if len(value)>1 and value[0]=="'" and value[1] in '=+@-':
        if original==value:return value,False
        if original==value[1:]:return value[1:],False
        return value,True  # Preserve raw edited value for inspection; do not guess.
    return value,False


def validate(source_bytes,csv_bytes):
    source_hash=hashlib.sha256(source_bytes).hexdigest()
    source=[json.loads(s) for s in source_bytes.decode('utf-8').splitlines() if s.strip()]
    by_id={r['id']:r for r in source}
    if not source or len(by_id)!=len(source):raise ValueError('Empty or duplicate source IDs')
    if any(r.get('annotation_status')!='awaiting_human_review' or r.get('training_eligible') is not False
           or r.get('generation_input_allowed') is not False for r in source):
        raise ValueError('Expected the reserved, unapproved human-review snapshot')
    reader=csv.DictReader(io.StringIO(csv_bytes.decode('utf-8-sig')))
    if reader.fieldnames!=FIELDS:raise ValueError('Unexpected CSV schema')
    output=[];seen=set();reviewers=set()
    for number,row in enumerate(reader,2):
        if None in row or any(v is None for v in row.values()):raise ValueError(f'Malformed row {number}')
        if row['id'] not in by_id or row['id'] in seen:raise ValueError(f'Unknown or repeated ID at row {number}')
        seen.add(row['id']);original=by_id[row['id']]
        if row['source_sha256']!=source_hash or row['review_schema']!='fresh_public_v1':raise ValueError('Review source/schema mismatch')
        if row['received_at'] or original.get('received_at') is not None:raise ValueError('This batch has no verified receipt times')
        if row['label'] not in LABELS|{'hold','exclude'}:raise ValueError('Invalid decision')
        if row['privacy_checked'] not in {'true','false'}:raise ValueError('Invalid privacy value')
        if not row['reviewer'].strip() or not row['note'].strip():raise ValueError('Reviewer and reason required')
        reviewers.add(row['reviewer'].strip())
        labeled=row['label'] in LABELS
        if labeled and (row['privacy_checked']!='true' or not row['text'].strip()):raise ValueError('Labeled rows require text and privacy confirmation')
        converted={};ambiguous=[]
        for field in ('subject','text','note'):
            converted[field],flag=decode_cell(row[field],original.get(field) if field!='note' else None)
            if flag:ambiguous.append(field)
        result=dict(original)
        result.update(subject=converted['subject'],text=converted['text'],
                      label=row['label'] if labeled else None,review_decision=row['label'],
                      reviewer=row['reviewer'].strip(),reviewer_type='human',review_note=converted['note'],
                      reviewer_identity_verification='self_reported_csv',
                      privacy_checked=row['privacy_checked']=='true',
                      annotation_status='human_reviewed_pending_group_audit' if labeled else 'human_deferred' if row['label']=='hold' else 'human_excluded',
                      human_label_provided=labeled,human_approved=False,
                      training_eligible=False,generation_input_allowed=False,public_release_approved=False,
                      split='unassigned',template_group=None,received_at=None,
                      text_edited=converted['text']!=original['text'] or converted['subject']!=original.get('subject',''),
                      source_sha256=source_hash,review_csv_sha256=hashlib.sha256(csv_bytes).hexdigest(),
                      csv_encoding_fields_needing_review=ambiguous,
                      raw_export_cells={k:row[k] for k in ('subject','text','note')})
        output.append(result)
    if not output:raise ValueError('No review decisions')
    if len(reviewers)!=1:raise ValueError('Use a separate export for each reviewer')
    return output


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,default=Path('data/private/fresh_public_review_v1/candidates.jsonl'))
    p.add_argument('--csv',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    if args.out.exists():raise FileExistsError('Preserve previous review imports')
    rows=validate(args.source.read_bytes(),args.csv.read_bytes())
    timestamp=datetime.now(timezone.utc).isoformat()
    for row in rows:row['imported_at']=timestamp
    args.out.mkdir(parents=True)
    (args.out/'decisions.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),encoding='utf-8')
    summary=dict(imported_decisions=len(rows),labels=dict(Counter(r['label'] for r in rows if r['label'])),
                 holds=sum(r['review_decision']=='hold' for r in rows),exclusions=sum(r['review_decision']=='exclude' for r in rows),
                 edited_rows=sum(r['text_edited'] for r in rows),
                 csv_encoding_review_rows=sum(bool(r['csv_encoding_fields_needing_review']) for r in rows),
                 source_sha256=rows[0]['source_sha256'],review_csv_sha256=rows[0]['review_csv_sha256'],
                 assigned_to_final_test=0,training_eligible=0,public_release_approved=0)
    (args.out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
