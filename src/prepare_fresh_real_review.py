"""Reserve unread real-source candidates using automated grouping, without exposing bodies."""
import hashlib
import json
from collections import Counter
from pathlib import Path
from audit_final_families import normalize, shingles
from prepare_public_real_privacy import prepare

ROOT=Path(__file__).resolve().parents[1]

def load(path):
    return [json.loads(s) for s in (ROOT/path).read_text(encoding='utf-8').splitlines() if s.strip()]

def signature(row):
    body=normalize(row['text'],True)
    return normalize(row['text']),body,normalize(row.get('subject') or '',True),shingles(body)

def linked(a,b):
    return (a[0]==b[0] or (len(a[1])>=40 and a[1]==b[1]) or
            (len(a[2])>=8 and a[2]==b[2]) or
            (len(a[3])>=30 and len(b[3])>=30 and 2*len(a[3]&b[3])/(len(a[3])+len(b[3]))>=.85))

def main():
    out=ROOT/'data/private/fresh_public_review_v1'
    if out.exists():raise FileExistsError(out)
    sources=[('nus','data/external/nus_real_audit_v1/screen_v1/screening_candidates.jsonl',
              'data/external/nus_real_audit_v1/screen_v1/development_exposure.jsonl','source_contributor',20),
             ('enron','data/external/enron_real_audit_v1/cached_screen_v1/screening_candidates.jsonl',
              'data/external/enron_real_audit_v1/development_exposure.jsonl','source_mailbox',40)]
    prefix=load('data/external/enron_real_audit_v1/prefix_fit30.jsonl')
    prior=list(prefix)
    pools=[];input_hashes={}
    for name,path,ledger,groupkey,target in sources:
        rows=load(path);seen=load(ledger);seenids={r['id'] for r in seen}
        viewed=[r for r in rows if r['id'] in seenids]
        viewed+=prefix if name=='enron' else []
        groups={r[groupkey] for r in viewed}
        pools.append((name,[r for r in rows if r['id'] not in seenids and r[groupkey] not in groups],groupkey,target))
        prior+=viewed if name=='nus' else [r for r in viewed if r not in prior]
        for p in [path,ledger]:input_hashes[p]=hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
    # Automated comparison only; no reserved nine-message holdout is read.
    for path in ['data/private/development36_adjudicated_v1.jsonl','data/private/final_review_round1.jsonl',
                 'data/private/additional_real_ai_review_v1/reviewed.jsonl',
                 'data/synthetic/final_assistant_reviewed_v1/reviewed.jsonl','data/synthetic/briefed_reviewed_v1/reviewed.jsonl']:
        prior+=load(path);input_hashes[path]=hashlib.sha256((ROOT/path).read_bytes()).hexdigest()
    compared=[signature(r) for r in prior];selected=[];counts={};rawselected=[]
    for name,pool,groupkey,target in pools:
        order=sorted(pool,key=lambda r:({'action_and_time':0,'action_only':1,'other':2}[r['sampling_stratum']],
                                        hashlib.sha256(('fresh-review-v1:'+r['id']).encode()).hexdigest()))
        groups=set();rejected=0
        for row in order:
            if len(groups)>=target:break
            if row[groupkey] in groups:continue
            sig=signature(row)
            if any(linked(sig,p) for p in compared):rejected+=1;continue
            groups.add(row[groupkey]);compared.append(sig);rawselected.append(row)
            revised,_=prepare(row)
            revised.update(label=None,annotation_status='awaiting_human_review',split='human_review_candidate',
                           assistant_semantic_review=False,automated_processing=True,development_exposed=False,
                           training_eligible=False,generation_input_allowed=False,human_approved=False,
                           public_release_approved=False)
            selected.append(revised)
        counts[name]=dict(eligible_rows_after_seen_group_exclusion=len(pool),selected=len(groups),
                         target=target,automated_family_rejections=rejected)
    out.mkdir(parents=True)
    raw=''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in selected).encode('utf-8')
    (out/'candidates.jsonl').write_bytes(raw)
    (out/'source_records.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rawselected),encoding='utf-8')
    reservation=[dict(id=r['id'],source=r['source'],body_sha256=hashlib.sha256(normalize(r['text']).encode()).hexdigest(),
                      status='reserved_for_human_review_not_final_test',generation_input_allowed=False) for r in rawselected]
    (out/'reservations.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in reservation))
    summary=dict(rows=len(selected),sources=counts,approved_labels=0,final_test_locked=False,
                 assistant_semantic_review=False,automated_grouping_only=True,
                 input_hashes=input_hashes,review_source_sha256=hashlib.sha256(raw).hexdigest(),
                 receipt_times_verified=0,
                 limitations=['No claims of class balance or semantic suitability before human review.',
                              'One candidate per unviewed contributor/mailbox; this is not verified conversation independence.',
                              'Automated exact/subject/template/near-duplicate screen can miss semantic overlap.',
                              'Receipt time absent; source times are not receipt times.',
                              'Public historical corpora may occur in model pretraining.',
                              'Automatic redaction is incomplete; manual privacy and context review required.'])
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    (ROOT/'results/fresh_public_review_preparation.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))

if __name__=='__main__':main()
