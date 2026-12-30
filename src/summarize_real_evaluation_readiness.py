"""Report aggregate evaluation readiness without changing labels or splits."""
import hashlib
import json
from collections import Counter
from pathlib import Path


def main():
    root = Path(__file__).resolve().parents[1]
    source = root / 'data/private/final_review_round1.jsonl'
    audit_path = root / 'runs/private/final_family_audit_v2/family_suggestions.json'
    rows = [json.loads(line) for line in source.read_text(encoding='utf-8').splitlines() if line.strip()]
    audit = json.loads(audit_path.read_text(encoding='utf-8'))
    by_id = {r['id']: r for r in rows}
    if len(by_id) != len(rows):
        raise ValueError('Duplicate source IDs')
    pending = [r for r in audit['pending'] if r['dataset'] == 'reviewed_recent']
    if {r['id'] for r in pending} != set(by_id):
        raise ValueError('Audit does not exactly cover the reviewed source')
    if any(r['split'] != 'unassigned' or r['training_eligible'] for r in rows):
        raise ValueError('Source assignment changed; reassess report')
    flagged = {r['id'] for r in pending if r['screening_flags'] or r['linked_to_seen_development']}
    remaining = [r for r in rows if r['id'] not in flagged]
    report = {
        'status': 'candidate_audit_only_not_locked_evaluation',
        'human_reviewed_rows': len(rows),
        'class_counts': dict(Counter(r['label'] for r in rows)),
        'annotation_status_counts': dict(Counter(r['annotation_status'] for r in rows)),
        'provisional_family_components': len({r['provisional_family'] for r in pending}),
        'seen_development_family_flags': sum(r['linked_to_seen_development'] for r in pending),
        'rows_with_screening_flags': sum(bool(r['screening_flags']) for r in pending),
        'hypothetical_rows_after_flag_quarantine': len(remaining),
        'hypothetical_class_counts_after_flag_quarantine': dict(Counter(r['label'] for r in remaining)),
        'quarantine_applied': False,
        'labels_changed': False,
        'split_locked': False,
        'new_model_evaluation_performed': False,
        'reserved_holdout_bodies_read': False,
        'limitations': [
            'One urgent and one unclear example cannot establish reliable class performance.',
            'Automated grouping is provisional and does not establish independence.',
            'Annotation and audit access must be disclosed; strict blindness is not claimed.',
            'Public AI-labeled development messages cannot substitute for human test labels.',
            'Private inbox and action-enriched public samples have different selection mechanisms.'
        ],
        'source_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
        'audit_sha256': hashlib.sha256(audit_path.read_bytes()).hexdigest(),
    }
    output = root / 'results/real_evaluation_readiness.json'
    output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
