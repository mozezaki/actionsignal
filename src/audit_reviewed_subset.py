"""Carry conservative source groups and overlap holds through a review-only subset."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line.strip()]


def inherit(previous, current, assignments):
    old = {r['id']: r for r in previous}
    groups = {r['id']: r for r in assignments}
    if len(old) != len(previous) or len(groups) != len(assignments) or set(old) != set(groups):
        raise ValueError('Prior identity/group coverage mismatch')
    if len({r['id'] for r in current}) != len(current) or not current:
        raise ValueError('Empty or duplicate current identities')
    result = []
    for row in current:
        before = old.get(row['id'])
        if before is None or any(row.get(k) != before.get(k) for k in
                                  ['text', 'subject', 'source_group', 'similarity_family', 'received_at']):
            raise ValueError('New or changed source context needs a fresh group audit')
        assigned = groups[row['id']]
        if assigned['final_test_eligible'] or assigned['split_assigned']:
            raise ValueError('Unexpected approved split')
        if any(row.get(k) for k in ['human_approved', 'training_eligible', 'final_test_eligible',
                                   'generation_input_allowed', 'public_release_approved']):
            raise ValueError('Unexpected approval promotion')
        result.append(dict(assigned))
    return sorted(result, key=lambda r: r['id'])


def main():
    p = argparse.ArgumentParser()
    for name in ['previous', 'current', 'assignments', 'out', 'report']:
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    if a.out.exists() or a.report.exists():
        raise FileExistsError('Preserve earlier snapshots')
    rows = load(a.current)
    assigned = inherit(load(a.previous), rows, load(a.assignments))
    sizes = Counter(r['split_group'] for r in assigned)
    a.out.mkdir(parents=True)
    dest = a.out / 'assignments.jsonl'
    dest.write_text(''.join(json.dumps(r) + '\n' for r in assigned), encoding='utf-8')
    report = dict(rows=len(rows), labels=dict(Counter(r['label'] for r in rows)),
        conservative_split_groups=len(sizes), largest_group=max(sizes.values()),
        inherited_reserved_hold_rows=sum(r['reserved_overlap_hold'] for r in assigned),
        previous_sha256=digest(a.previous), current_sha256=digest(a.current),
        previous_assignments_sha256=digest(a.assignments), assignments_sha256=digest(dest),
        runner_sha256=digest(Path(__file__)), reserved_bodies_read=False, new_similarity_scan=False,
        source_context_unchanged=True, split_assigned=False, final_test_rows_added=0,
        limitations=['Inherited conservative groups and holds; removed intermediaries never split a prior group.',
                    'Review-only subset of exposed development data; no independence or human-gold approval.'])
    text = json.dumps(report, indent=2) + '\n'
    (a.out / 'summary.json').write_text(text, encoding='utf-8')
    a.report.write_text(text, encoding='utf-8')
    print(text)


if __name__ == '__main__':
    main()
