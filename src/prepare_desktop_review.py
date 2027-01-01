"""Select diverse development-only cases after cross-source family screening."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from prepare_fresh_real_review import signature, linked

ROOT=Path(__file__).resolve().parents[1]
def load(p):
    return [json.loads(s) for s in p.read_text(encoding='utf-8').splitlines() if s.strip()]

def main():
    p=argparse.ArgumentParser();p.add_argument('--intake',type=Path,required=True);a=p.parse_args()
    out=a.intake/'semantic_review';out.mkdir(exist_ok=False)
    paths=[ROOT/x for x in ['data/private/development36_adjudicated_v1.jsonl',
        'data/private/final_review_round1.jsonl','data/private/additional_real_ai_review_v1/reviewed.jsonl',
        'data/private/dot_email_intake_v1/assistant_review_20270101/reviewed.jsonl',
        'data/private/fresh_public_review_v1/source_records.jsonl',
        'data/private/spamassassin_pilot_v1/reviewed.jsonl']]
    for corpus in ['nus_real_audit_v1','enron_real_audit_v1']:
        paths+=list((ROOT/'data/external'/corpus).glob('**/semantic_review*/reviewed.jsonl'))
    prior=[r for path in paths for r in load(path) if r.get('text')]
    compared=[signature(r) for r in prior];eligible=[];rejected=[]
    for r in load(a.intake/'enron_review_candidates.jsonl'):
        s=signature(r)
        if any(linked(s,b) for b in compared):rejected.append(r['id'])
        else:eligible.append(r);compared.append(s)
    selected=[];owners=Counter()
    for bucket,target in [('action_and_time',40),('action_only',10),('other',10)]:
        count=0
        for r in eligible:
            if count==target:break
            if r['sampling_stratum']!=bucket or len(r['text'])>2500 or owners[r['source_mailbox']]>=2:continue
            selected.append(r);owners[r['source_mailbox']]+=1;count+=1
    raw=''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in selected).encode('utf-8')
    (out/'selected.jsonl').write_bytes(raw)
    # Register planned exposure before displaying bodies; conservative even if review is interrupted.
    ledger=[dict(id=r['id'],source_mailbox=r['source_mailbox'],source_message_id=r.get('source_message_id'),
        body_sha256=hashlib.sha256(' '.join(r['text'].casefold().split()).encode()).hexdigest(),
        development_exposed=True,reason='Selected for assistant semantic review; never final test') for r in selected]
    (out/'development_exposure.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in ledger),encoding='utf-8')
    report=dict(prior_representations=len(prior),family_rejections=len(rejected),selected=len(selected),
        strata=dict(Counter(r['sampling_stratum'] for r in selected)),mailboxes=len(owners),
        selected_sha256=hashlib.sha256(raw).hexdigest(),reserved_nine_read=False,
        reserved_sixty_processing='Automated family comparison only',semantic_review_complete=False)
    (out/'selection.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
