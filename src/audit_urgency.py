"""Read-only audit of the current real-message pilot; no training or auto-approval."""
import argparse
import collections
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LABELS = ('urgent', 'non_urgent', 'unclear')

def audit(rows):
    counts = collections.Counter(r.get('proposed_label') or 'unassigned' for r in rows)
    texts = [' '.join(r.get('text', '').split()) for r in rows]
    lengths = [len(t) for t in texts]
    return {
        'task': 'three_class_action_urgency',
        'n': len(rows),
        'proposed_labels_not_gold': dict(counts),
        'annotation_status': dict(collections.Counter(r.get('annotation_status', 'missing') for r in rows)),
        'languages': dict(collections.Counter(r.get('language', 'unknown') for r in rows)),
        'missing_receipt_timestamps': sum(not r.get('received_at') for r in rows),
        'empty_texts': sum(not t for t in texts),
        'duplicate_ids': len(rows) - len({r.get('id') for r in rows}),
        'exact_text_duplicates_after_whitespace_normalization': len(texts) - len(set(texts)),
        'template_groups': len({r['template_group'] for r in rows if r.get('template_group')}),
        'characters': {'min': min(lengths, default=0), 'median': statistics.median(lengths) if lengths else 0, 'max': max(lengths, default=0)},
        'missing_proposed_classes': [label for label in LABELS if not counts[label]],
        'limitations': ['Proposed labels are not approved gold labels.', 'Unassigned labels are not automatically unclear.', 'Existing rows are development-only, not an independent test set.', 'No model effectiveness can be inferred from this audit.']
    }

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    rows = [json.loads(line) for line in args.data.read_text(encoding='utf-8-sig').splitlines() if line.strip()]
    result = audit(rows)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False, indent=2))
