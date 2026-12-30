"""Validate human CSV decisions without approving privacy, families or final splits."""
import argparse
import csv
import hashlib
import io
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from audit_email_candidates import audit
from import_fresh_real_review import decode_cell

ROOT=Path(__file__).resolve().parents[1]
FIELDS='id,label,privacy_checked,subject,text,note,received_at,source_sha256,reviewer,review_schema,receipt_evidence'.split(',')
LABELS={'urgent','non_urgent','unclear'}


def validate(source_bytes, review_bytes):
    audit(source_bytes)
    source_hash=hashlib.sha256(source_bytes).hexdigest()
    original={r['id']:r for r in csv.DictReader(io.StringIO(source_bytes.decode('utf-8-sig'),newline=''))}
    reader=csv.DictReader(io.StringIO(review_bytes.decode('utf-8-sig'),newline=''))
    if reader.fieldnames!=FIELDS:raise ValueError('Unexpected dot_email_v1 export schema')
    seen=set();reviewers=set();output=[]
    for number,row in enumerate(reader,2):
        if None in row or any(v is None for v in row.values()):raise ValueError(f'Malformed row{number}')
        if row['id'] not in original or row['id'] in seen:raise ValueError('Unknown or duplicate source ID')
        seen.add(row['id']);base=original[row['id']]
        if row['source_sha256']!=source_hash or row['review_schema']!='dot_email_v1':raise ValueError('Source hash or schema mismatch')
        if row['label'] not in LABELS|{'hold','exclude'}:raise ValueError('Invalid decision')
        if row['privacy_checked'] not in {'true','false'}:raise ValueError('Invalid privacy value')
        if not row['reviewer'].strip() or not row['note'].strip():raise ValueError('Reviewer and reason required')
        labeled=row['label'] in LABELS
        if labeled and (row['privacy_checked']!='true' or not row['text'].strip()):raise ValueError('Labeled rows require text and privacy check')
        reviewers.add(row['reviewer'].strip())
        received=row['received_at'] or None
        if received:
            try:
                stamp=datetime.fromisoformat(received.replace('Z','+00:00'))
                if stamp.tzinfo is None or stamp.utcoffset() is None:raise ValueError()
            except ValueError:raise ValueError('Verified receipt needs valid ISO timestamp and timezone') from None
            if not row['receipt_evidence'].strip():raise ValueError('Receipt verification evidence required')
        elif row['receipt_evidence'].strip():raise ValueError('Evidence supplied without a verified receipt time')
        converted={};ambiguous=[]
        for field in ['subject','text','note','receipt_evidence']:
            converted[field],flag=decode_cell(row[field],base.get(field) if field in {'subject','text'} else None)
            if flag:ambiguous.append(field)
        output.append(dict(id=row['id'],source_type='real_email',language=base['language'],
            subject=converted['subject'],text=converted['text'],label=row['label'] if labeled else None,
            review_decision=row['label'],review_note=converted['note'],reviewer=row['reviewer'].strip(),
            reviewer_type='human',reviewer_identity_verification='self_reported_csv',
            annotation_status='human_reviewed_pending_group_audit' if labeled else 'human_deferred' if row['label']=='hold' else 'human_excluded',
            human_label_provided=labeled,human_approved=False,privacy_checked=row['privacy_checked']=='true',
            source_suggested_label=base['suggested_label'],source_claimed_received_at=base['received_at'],
            source_sent_at=base['source_sent_at'],received_at=received,
            receipt_verification_status='human_self_reported_pending_evidence_audit' if received else 'unverified',
            receipt_evidence=converted['receipt_evidence'],source_family_id=base['family_id'],template_group=None,
            split='unassigned',training_eligible=False,generation_input_allowed=False,public_release_approved=False,
            dot_ai_screened=True,original_bytes_verified=False,
            parsed_text_snapshot_sha256=source_hash,review_csv_sha256=hashlib.sha256(review_bytes).hexdigest(),
            text_edited=converted['subject']!=base['subject'] or converted['text']!=base['text'],
            csv_encoding_fields_needing_review=ambiguous,raw_export_cells=row))
    if not output:raise ValueError('No review decisions')
    if len(reviewers)!=1:raise ValueError('Separate exports required for different reviewers')
    return output


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,default=ROOT/'data/private/dot_email_intake_v1/library_text_snapshot.csv')
    parser.add_argument('--csv',type=Path,required=True);parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    if not args.out.resolve().is_relative_to((ROOT/'data/private').resolve()):raise ValueError('Output must stay under data/private')
    if args.out.exists():raise FileExistsError('Preserve earlier imports')
    rows=validate(args.source.read_bytes(),args.csv.read_bytes())
    for row in rows:row['imported_at']=datetime.now(timezone.utc).isoformat()
    args.out.mkdir(parents=True)
    (args.out/'decisions.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),encoding='utf-8')
    summary=dict(decisions=len(rows),human_supplied_labels=dict(Counter(r['label'] for r in rows if r['label'])),
        holds=sum(r['review_decision']=='hold' for r in rows),exclusions=sum(r['review_decision']=='exclude' for r in rows),
        receipt_verification_self_reports=sum(r['received_at'] is not None for r in rows),
        approved_for_final_test=0,training_eligible=0,original_bytes_verified=False)
    (args.out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
