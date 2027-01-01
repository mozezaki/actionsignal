"""Freeze and record a full-text assistant review of new private candidates."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from record_remaining_desktop_review import load_decisions

ROOT = Path(__file__).resolve().parents[1]


def load(path):
    return [json.loads(s) for s in path.read_text(encoding='utf-8').splitlines() if s.strip()]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['prepare','record'])
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--batch-id', required=True)
    parser.add_argument('--limit', type=int, default=60)
    args = parser.parse_args()
    if not args.batch_id.replace('_','').isalnum() or args.limit < 1:
        raise ValueError('Invalid batch arguments')
    source = load(args.source)
    if len({r['id'] for r in source}) != len(source):
        raise ValueError('Duplicate candidate ids')
    if args.mode == 'prepare':
        if args.out.exists():
            raise FileExistsError('Preserve existing batch')
        ordered = sorted(source, key=lambda r:hashlib.sha256((args.batch_id+':'+r['id']).encode()).hexdigest())
        selected = [r for r in ordered if r['source']=='NUS English 2015 XML'][:args.limit]
        used = {r['id'] for r in selected}
        groups = Counter(r['source_group'] for r in selected)
        for cap in range(1, len(ordered)+1):
            for row in ordered:
                if len(selected) >= args.limit:
                    break
                if row['id'] not in used and groups[row['source_group']] < cap:
                    selected.append(row)
                    used.add(row['id'])
                    groups[row['source_group']] += 1
            if len(selected) >= min(args.limit,len(ordered)):
                break
        args.out.mkdir(parents=True)
        (args.out/'selected.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in selected),encoding='utf-8')
        summary = dict(batch_id=args.batch_id, rows=len(selected), candidate_pool_rows=len(source),
                       input_sha256=digest(args.source), selected_sha256=digest(args.out/'selected.jsonl'),
                       sources=dict(Counter(r['source'] for r in selected)), source_groups=len(groups),
                       selection='SMS candidates first, then salted-hash ordered source-group round-robin',
                       labels_assigned=0, assistant_semantic_review=False, human_approved=False)
        (args.out/'selection.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
        print(json.dumps(summary,indent=2))
        return
    summary = json.loads((args.out/'selection.json').read_text(encoding='utf-8'))
    if summary['batch_id'] != args.batch_id or summary['input_sha256'] != digest(args.source) or summary['selected_sha256'] != digest(args.out/'selected.jsonl'):
        raise ValueError('Review input changed')
    selected = load(args.out/'selected.jsonl')
    byid = {r['id']:r for r in source}
    if any(r != byid.get(r['id']) for r in selected):
        raise ValueError('Selection not a source subset')
    decisions = load_decisions(args.out)
    if len(decisions) != len(selected):
        raise ValueError('Incomplete decisions')
    target = args.out/'reviewed.jsonl'
    public = ROOT/'results'/('real_candidate_review_'+args.batch_id+'.json')
    if target.exists() or public.exists():
        raise FileExistsError('Preserve completed review')
    reviewed = []
    for row,(code,domain,reason) in zip(selected,decisions):
        row = dict(row)
        row.update(label={'U':'urgent','N':'non_urgent','C':'unclear','E':None,'H':None}[code],
                   decision={'E':'exclude','H':'hold'}.get(code,'keep'),domain=domain,reason=reason,
                   reviewer_type='assistant_ai',label_origin='assistant_full_text_review',
                   assistant_semantic_review=True,local_model_reviewed=False,
                   human_approved=False,independent_human_gold=False,training_eligible=False,
                   final_test_eligible=False,generation_input_allowed=False,public_release_approved=False,
                   split='development_only',development_exposed=True,review_batch=args.batch_id,
                   review_status='assistant_reviewed_development_only',annotation_status='assistant_reviewed_development_only')
        reviewed.append(row)
    target.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in reviewed),encoding='utf-8')
    report = dict(batch_id=args.batch_id,full_text_reviewed=len(reviewed),
                  candidate_pool_rows=len(source),remaining_candidates=len(source)-len(reviewed),
                  decisions=dict(Counter(r['decision'] for r in reviewed)),
                  retained_labels=dict(Counter(r['label'] for r in reviewed if r['decision']=='keep')),
                  sources=dict(Counter(r['source'] for r in reviewed)),
                  input_sha256=digest(args.source),selected_sha256=digest(args.out/'selected.jsonl'),
                  reviewed_sha256=digest(target),runner_sha256=digest(Path(__file__)),
                  human_approved=0,training_rows_added=0,final_test_rows_added=0,
                  limitations=['Keyword-enriched assistant AI review, not independent human gold or a prevalence estimate.',
                               'New bodies share source groups with development data and are not an untouched group-independent test.',
                               'Original receipt times remain unknown. No attachments or links opened.',
                               'Retained messages remain private, with residual identifier and family limitations.',
                               'No original or hypothetical receipt timestamps were invented.'])
    for path in [args.out/'summary.json',public]:
        path.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2))


if __name__ == '__main__':
    main()
