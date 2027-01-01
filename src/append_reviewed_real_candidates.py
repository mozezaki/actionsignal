"""Append explicitly reviewed real candidates to an immutable development inventory."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from audit_enron_real import normalized_key

ROOT = Path(__file__).resolve().parents[1]


def load(path):
    return [json.loads(s) for s in path.read_text(encoding='utf-8').splitlines() if s.strip()]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def combine(base, reviewed):
    added = []
    for row in reviewed:
        if row['decision'] != 'keep':
            continue
        if not row.get('assistant_semantic_review') or row.get('label') not in ['urgent','non_urgent','unclear']:
            raise ValueError('Candidate lacks explicit assistant annotation')
        row = dict(row)
        row.update(similarity_family='immediate_'+row['id'], family_size=1,
                   family_screen_status='candidate_selection_char_similarity_0.90_not_semantic_certification',
                   reserved_similarity_hold=False,inventory_disposition='retained',
                   review_queue='assistant_reviewed',split='development_only',development_exposed=True,
                   human_approved=False,independent_human_gold=False,training_eligible=False,
                   final_test_eligible=False,generation_input_allowed=False,public_release_approved=False)
        added.append(row)
    rows = base + added
    if len({r['id'] for r in rows}) != len(rows) or len({normalized_key(r['text']) for r in rows}) != len(rows):
        raise ValueError('Duplicate id or body across inventory')
    if any(r['label']=='urgent' and not r.get('assistant_semantic_review') for r in rows):
        raise ValueError('Urgent example lacks full-text review')
    return rows, added


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--base',type=Path,required=True)
    parser.add_argument('--review',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--version',required=True)
    args = parser.parse_args()
    if not args.version.replace('_','').isalnum():
        raise ValueError('Invalid version')
    public = ROOT/'results'/('real_working_inventory_'+args.version+'.json')
    if args.out.exists() or public.exists():
        raise FileExistsError('Preserve inventory versions')
    base = load(args.base)
    reviewed = load(args.review)
    rows,added = combine(base,reviewed)
    args.out.mkdir(parents=True)
    target = args.out/'real_messages.jsonl'
    target.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),encoding='utf-8')
    summary = dict(version=args.version,base_rows=len(base),new_reviewed_rows=len(reviewed),
                   added_retained_rows=len(added),total_rows=len(rows),
                   labels=dict(Counter(r['label'] for r in rows)),
                   label_origins=dict(Counter(r['label_origin'] for r in rows)),
                   sources=dict(Counter(r['source'] for r in rows)),
                   all_urgent_assistant_reviewed=True,human_approved=0,training_rows_added=0,final_test_rows_added=0,
                   base_sha256=digest(args.base),review_sha256=digest(args.review),inventory_sha256=digest(target),
                   runner_sha256=digest(Path(__file__)),
                   limitations=['Provisional private development inventory, not human gold or a final test.',
                                'Approximate similarity screening does not certify semantic independence.',
                                'Source groups overlap existing development data. Residual privacy and unverified receipt limitations remain.',
                                'Frozen v1, previous Library exports, and old experimental inputs remain unchanged.'])
    for path in [args.out/'summary.json',public]:
        path.write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(summary,indent=2))


if __name__ == '__main__':
    main()
