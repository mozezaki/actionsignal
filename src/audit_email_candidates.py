"""Validate Dot's private candidate CSV; never approve labels or assign a split."""
import argparse
import csv
import hashlib
import io
import json
from collections import Counter
from datetime import datetime
from pathlib import Path

FIELDS = 'id,source_type,language,sender_category,subject,text,received_at,source_sent_at,timestamp_basis,deadline_at,suggested_label,label_reason,action_required,domain,family_id,redaction_notes,review_status,human_label,split,training_allowed,generation_allowed'.split(',')


def audit(raw):
    reader = csv.DictReader(io.StringIO(raw.decode('utf-8-sig'), newline=''))
    if reader.fieldnames != FIELDS:
        raise ValueError('Unexpected candidate CSV columns or order')
    counts = {key: Counter() for key in ('suggested_label', 'language', 'domain')}
    issues = Counter(); ids = set(); bodies = set(); families = set(); total = 0
    for number, row in enumerate(reader, 2):
        if None in row or any(v is None for v in row.values()):
            raise ValueError(f'Malformed CSV row {number}')
        if not row['id'].strip() or row['id'] in ids:
            raise ValueError(f'Empty or duplicate ID at row {number}')
        ids.add(row['id']); total += 1
        expected = dict(source_type='email', review_status='ai_suggested_pending_human_review',
                        human_label='', split='unassigned', training_allowed='false', generation_allowed='false')
        if any(row[k] != value for k, value in expected.items()):
            raise ValueError(f'Unexpected provenance or permission flags at row {number}')
        if row['suggested_label'] not in {'urgent', 'non_urgent', 'unclear'} or row['language'] not in {'he', 'en'}:
            raise ValueError(f'Invalid label or language at row {number}')
        if not row['text'].strip() or not row['label_reason'].strip():
            raise ValueError(f'Missing text or label reason at row {number}')
        for key in counts: counts[key][row[key]] += 1
        body = ' '.join(row['text'].casefold().split())
        if body in bodies: issues['duplicate_normalized_body'] += 1
        bodies.add(body)
        if row['family_id'].strip(): families.add(row['family_id'])
        else: issues['missing_family_id'] += 1
        for key in ('received_at', 'source_sent_at', 'deadline_at'):
            if not row[key]:
                issues[f'missing_{key}'] += 1
                continue
            try:
                value = datetime.fromisoformat(row[key].replace('Z', '+00:00'))
                if value.tzinfo is None or value.utcoffset() is None: raise ValueError()
            except ValueError:
                raise ValueError(f'Invalid or timezone-free {key} at row {number}') from None
        if row['received_at'] and not row['timestamp_basis'].strip():
            issues['receipt_without_evidence_description'] += 1
        if not row['redaction_notes'].strip(): issues['missing_redaction_notes'] += 1
        if any(v.lstrip().startswith(('=', '+', '-', '@')) for v in row.values()):
            issues['unescaped_formula_like_cell'] += 1
        if any(v.startswith(("'=", "'+", "'-", "'@")) for v in row.values()):
            issues['escaped_cells_preserved_for_review'] += 1
    if not total: raise ValueError('Empty candidate file')
    return dict(stage='candidate_csv_structural_audit_only', rows=total,
                source_sha256=hashlib.sha256(raw).hexdigest(), counts=counts,
                distinct_family_ids=len(families), issues=issues,
                human_approved=0, imported_rows=0, final_test=False,
                limitations=['Does not verify receipt evidence, redaction completeness or label correctness.',
                             'Does not compare against existing project messages or establish family independence.',
                             'No texts, identifiers, timestamps or predictions are included in this report.',
                             'Candidates remain AI suggestions; no training, generation or final-test approval.'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--csv', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(audit(args.csv.read_bytes()), indent=2))


if __name__ == '__main__': main()
