"""Import immutable first-pass synthetic reviews without granting training eligibility."""
import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
from import_final_review import unescape

FIELDS = ['id', 'label', 'quality_checked', 'subject', 'text', 'note', 'received_at', 'source_sha256']
LABELS = {'urgent', 'non_urgent', 'unclear'}


def validate(source_bytes, csv_text, reviewer):
    if not reviewer.strip():
        raise ValueError('Reviewer identifier required')
    source = [json.loads(line) for line in source_bytes.decode('utf-8').splitlines() if line.strip()]
    originals = {r['id']: r for r in source}
    if len(source) != len(originals) or not source:
        raise ValueError('Source is empty or has duplicate IDs')
    for r in source:
        if r.get('source_type') != 'synthetic' or r.get('proposed_label') not in LABELS:
            raise ValueError('Expected synthetic candidates with proposed labels')
        if r.get('arm') not in {'general', 'targeted'} or not r.get('template_group'):
            raise ValueError('Missing arm or family metadata')
    source_hash = hashlib.sha256(source_bytes).hexdigest()
    reader = csv.DictReader(io.StringIO(csv_text.lstrip('\ufeff')))
    if reader.fieldnames != FIELDS:
        raise ValueError('Expected synthetic review columns, including quality_checked')
    decisions, seen = [], set()
    for number, raw in enumerate(reader, 2):
        if None in raw or any(v is None for v in raw.values()):
            raise ValueError(f'Malformed CSV row {number}')
        row = {k: unescape(v) for k, v in raw.items()}
        if row['id'] not in originals or row['id'] in seen:
            raise ValueError(f'Unknown or repeated ID at row {number}')
        seen.add(row['id'])
        original = originals[row['id']]
        if row['source_sha256'] != source_hash:
            raise ValueError(f'Source hash mismatch at row {number}')
        if any(row[k] != original[k] for k in ['subject', 'text', 'received_at']):
            raise ValueError(f'Original wording/time changed at row {number}; use a separate revision')
        if row['label'] not in LABELS | {'exclude'} or row['quality_checked'] not in {'true', 'false'}:
            raise ValueError(f'Invalid review decision at row {number}')
        excluded = row['label'] == 'exclude'
        if not excluded and row['quality_checked'] != 'true':
            raise ValueError(f'Included row needs quality confirmation at row {number}')
        decision = dict(original)
        decision.update(label=None if excluded else row['label'], review_note=row['note'],
                        reviewer=reviewer.strip(), quality_checked=row['quality_checked'] == 'true',
                        annotation_status='human_excluded' if excluded else 'human_reviewed_pending_group_audit',
                        first_pass_label_agreement=not excluded and row['label'] == original['proposed_label'],
                        training_eligible=False, split='unassigned', source_sha256=source_hash)
        decisions.append(decision)
    if not decisions:
        raise ValueError('Empty review export')
    return source, decisions


def summarize(source, decisions):
    by_arm = {}
    for arm in ['general', 'targeted']:
        expected = sum(r['arm'] == arm for r in source)
        rows = [r for r in decisions if r['arm'] == arm]
        agreed = sum(r['first_pass_label_agreement'] for r in rows)
        by_arm[arm] = dict(expected=expected, reviewed=len(rows), first_pass_agreed=agreed,
                           excluded=sum(r['label'] is None for r in rows),
                           relabeled=sum(r['label'] is not None and not r['first_pass_label_agreement'] for r in rows),
                           first_pass_agreement=agreed / len(rows) if rows else None)
    complete = len(decisions) == len(source)
    numeric_gate = (complete and len(source) == 60 and all(
        x['expected'] == 30 and x['first_pass_agreed'] >= 27 for x in by_arm.values()))
    return dict(source_rows=len(source), reviewed_rows=len(decisions), complete=complete,
                by_arm=by_arm, reviewed_labels=dict(Counter(r['label'] or 'exclude' for r in decisions)),
                numeric_first_pass_gate_passed=numeric_gate,
                family_coherence_audit='pending', semantic_duplicate_audit='pending',
                scaling_authorized=False, training_eligible_rows=0,
                interpretation='Operational quality screen, not a statistical guarantee. Relabels and exclusions do not count as first-pass agreement. A numeric pass alone does not clear systematic or family-coherence errors.')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source', type=Path, required=True)
    p.add_argument('--csv', type=Path, required=True)
    p.add_argument('--reviewer', required=True)
    p.add_argument('--run', type=Path, required=True)
    a = p.parse_args()
    raw_csv = a.csv.read_bytes()
    source, decisions = validate(a.source.read_bytes(), raw_csv.decode('utf-8-sig'), a.reviewer)
    for row in decisions:
        row['review_csv_sha256'] = hashlib.sha256(raw_csv).hexdigest()
    report = summarize(source, decisions)
    a.run.mkdir(parents=True, exist_ok=False)
    (a.run / 'decisions.jsonl').write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in decisions), encoding='utf-8')
    (a.run / 'summary.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report))


if __name__ == '__main__':
    main()
