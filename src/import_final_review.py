"""Validate offline review exports; retain decisions without declaring test independence."""
import argparse
import csv
import hashlib
import io
import json
from datetime import datetime, timezone
from pathlib import Path

FIELDS = ['id', 'label', 'privacy_checked', 'subject', 'text', 'note', 'received_at', 'source_sha256']
LABELS = {'urgent', 'non_urgent', 'unclear', 'exclude'}


def unescape(value):
    # The review exporter prefixes only formula-sensitive cells.
    return value[1:] if len(value) > 1 and value[0] == "'" and value[1] in '=+@-' else value


def validate(source_bytes, csv_text, reviewer, minimum_received_at='2026-12-21T00:00:00Z'):
    if not reviewer.strip():
        raise ValueError('A reviewer identifier is required')
    source_hash = hashlib.sha256(source_bytes).hexdigest()
    candidates = [json.loads(line) for line in source_bytes.decode('utf-8').splitlines() if line.strip()]
    by_id = {r['id']: r for r in candidates}
    if len(by_id) != len(candidates):
        raise ValueError('Duplicate source IDs')
    reader = csv.DictReader(io.StringIO(csv_text.lstrip('\ufeff')))
    if reader.fieldnames != FIELDS:
        raise ValueError('CSV columns do not match the review export')
    decisions, seen = [], set()
    for line_number, raw in enumerate(reader, 2):
        if None in raw or any(v is None for v in raw.values()):
            raise ValueError(f'Malformed CSV row {line_number}')
        row = {k: unescape(v) for k, v in raw.items()}
        item_id = row['id']
        if item_id not in by_id or item_id in seen:
            raise ValueError(f'Unknown or repeated ID at row {line_number}')
        seen.add(item_id)
        original = by_id[item_id]
        if row['source_sha256'] != source_hash or row['received_at'] != original['received_at']:
            raise ValueError(f'Source hash or receipt time mismatch at row {line_number}')
        if original['received_at'] < minimum_received_at:
            raise ValueError(f'Candidate outside this review window at row {line_number}')
        if row['label'] not in LABELS or row['privacy_checked'] not in {'true', 'false'}:
            raise ValueError(f'Invalid decision at row {line_number}')
        excluded = row['label'] == 'exclude'
        if not excluded and (row['privacy_checked'] != 'true' or not row['text'].strip()):
            raise ValueError(f'Included row requires privacy confirmation and text at row {line_number}')
        decisions.append({
            'id': item_id, 'label': None if excluded else row['label'],
            'subject': row['subject'], 'text': row['text'], 'review_note': row['note'],
            'received_at': row['received_at'], 'language': original.get('language'),
            'source_sha256': source_hash, 'reviewer': reviewer.strip(),
            'privacy_checked': row['privacy_checked'] == 'true',
            'annotation_status': 'human_excluded' if excluded else 'human_reviewed_pending_group_audit',
            'text_edited': row['text'] != original['text'] or row['subject'] != original.get('subject', ''),
            'split': 'unassigned', 'training_eligible': False,
            'template_group': None,
        })
    if not decisions:
        raise ValueError('No reviewed decisions found')
    return decisions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--csv', type=Path, required=True)
    parser.add_argument('--reviewer', required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--min-received-at', default='2026-12-21T00:00:00Z')
    args = parser.parse_args()
    source = args.source.read_bytes()
    csv_bytes = args.csv.read_bytes()
    rows = validate(source, csv_bytes.decode('utf-8-sig'), args.reviewer, args.min_received_at)
    imported_at = datetime.now(timezone.utc).isoformat()
    for row in rows:
        row['review_csv_sha256'] = hashlib.sha256(csv_bytes).hexdigest()
        row['imported_at'] = imported_at
    args.out.parent.mkdir(parents=True, exist_ok=True)
    # Exclusive creation protects earlier review rounds.
    with args.out.open('x', encoding='utf-8') as output:
        output.write(''.join(json.dumps(row, ensure_ascii=False) + '\n' for row in rows))
    print(json.dumps({'decisions': len(rows), 'excluded': sum(r['label'] is None for r in rows),
                      'assigned_to_test': 0, 'training_eligible': 0}))


if __name__ == '__main__':
    main()
