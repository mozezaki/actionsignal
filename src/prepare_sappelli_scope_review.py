"""Prepare a small AI-development scope sample, protecting existing review reservations."""
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from prepare_fresh_real_review import signature, linked
from prepare_public_real_privacy import prepare

ROOT=Path(__file__).resolve().parents[1]


def load(path):
    return [json.loads(s) for s in (ROOT/path).read_text(encoding='utf-8').splitlines() if s.strip()]


def owner_hint(folder):
    match=re.match(r'^([A-Za-z]+)_([A-Za-z]+)(?:_| )',folder or '')
    return f'{match[2].lower()}-{match[1][0].lower()}' if match else None


def main():
    out=ROOT/'data/external/sappelli_enron_audit_v1/scope_sample_v1'
    if out.exists():raise FileExistsError('Preserve earlier sample')
    rawpath='data/external/sappelli_enron_audit_v1/matched_v1/candidates.jsonl'
    rows=load(rawpath)
    fresh=load('data/private/fresh_public_review_v1/source_records.jsonl')
    prior=load('data/external/enron_real_audit_v1/prefix_fit30.jsonl')
    seenids={r['id'] for r in load('data/external/enron_real_audit_v1/development_exposure.jsonl')}
    prior += [r for r in load('data/external/enron_real_audit_v1/cached_screen_v1/screening_candidates.jsonl') if r['id'] in seenids]
    blocked_owners={r['source_mailbox'] for r in prior+fresh if 'source_mailbox' in r}
    for path in ['data/private/development36_adjudicated_v1.jsonl','data/private/final_review_round1.jsonl',
                 'data/private/additional_real_ai_review_v1/reviewed.jsonl']:
        prior+=load(path)
    signatures=[signature(r) for r in prior+fresh]
    counts=Counter();sample=[];selected=[];groups=Counter();redactions=Counter();decisions=[]
    order=sorted(rows,key=lambda r:hashlib.sha256(('sappelli-scope-v1:'+r['id']).encode()).hexdigest())
    for row in order:
        hint=owner_hint(row['source_folder']);reason=None
        if not 40<=len(row['text'].strip())<=4000:reason='outside_length_gate'
        elif hint is None:reason='unresolved_owner_hint'
        elif hint in blocked_owners:reason='seen_or_reserved_owner_hint'
        elif any(linked(signature(row),s) for s in signatures):reason='seen_or_reserved_wording_link'
        elif any(linked(signature(row),s) for s in selected):reason='within_sample_wording_link'
        elif groups[hint]>=2:reason='two_per_owner_hint_cap'
        elif len(sample)>=20:reason='sample_size_cap'
        if reason:
            counts[reason]+=1;decisions.append(dict(id=row['id'],decision='not_selected',reason=reason));continue
        revised,found=prepare(row);redactions.update(found)
        revised.update(owner_group_hint=hint,owner_mapping_verified=False,
            annotation_status='pending_ai_scope_review',development_exposed=False,assistant_semantic_review=False)
        sample.append(revised);selected.append(signature(row));groups[hint]+=1
        decisions.append(dict(id=row['id'],decision='pending_ai_scope_review'))
    out.mkdir(parents=True)
    data=''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in sample).encode('utf-8')
    (out/'candidates.jsonl').write_bytes(data)
    (out/'decisions.json').write_text(json.dumps(decisions,indent=2)+'\n')
    report=dict(source_rows=len(rows),sample_rows=len(sample),owner_hint_groups=len(groups),exclusions=dict(counts),
        redactions=dict(redactions),source_sha256=hashlib.sha256((ROOT/rawpath).read_bytes()).hexdigest(),
        sample_sha256=hashlib.sha256(data).hexdigest(),runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        human_approved=0,accepted_urgency_labels=0,semantic_review_completed=False,
        limitations=['Name-derived owner hints are conservative screening aids, not verified identity mapping.',
            'Automated matching can miss semantic overlap; this pool is for development review, never an independent test claim.',
            'Existing fresh60 bodies were compared only automatically; original nine private holdout bodies were not read.',
            'Full old-release message bodies remain unchanged except a separate automatic privacy copy.',
            'Immediate-reply source labels are known to the reviewer, so review is not blind.',
            'No receipt timestamps are verified; no training or generation use is allowed.'])
    (out/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    (ROOT/'results/sappelli_scope_preparation.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
