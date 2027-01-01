"""Cross-source screen and small AI-review selection; never assert independent gold."""
import hashlib
import json
from collections import Counter
from pathlib import Path
from prepare_fresh_real_review import signature,linked

ROOT=Path(__file__).resolve().parents[1]
def load(p):return [json.loads(s) for s in p.read_text(encoding='utf-8-sig').splitlines() if s.strip()]
def main():
    out=ROOT/'data/private/spamassassin_pilot_v1'
    if out.exists():raise FileExistsError('Preserve first pilot')
    source=ROOT/'data/external/spamassassin_real_audit_v1/screening_candidates.jsonl'
    rows=load(source)
    paths=[ROOT/p for p in ['data/private/development36_adjudicated_v1.jsonl',
        'data/private/final_review_round1.jsonl','data/private/additional_real_ai_review_v1/reviewed.jsonl',
        'data/private/dot_email_intake_v1/assistant_review_20270101/reviewed.jsonl',
        'data/private/fresh_public_review_v1/candidates.jsonl']]
    paths+=list((ROOT/'data/external/nus_real_audit_v1').glob('**/semantic_review*/reviewed.jsonl'))
    paths+=list((ROOT/'data/external/enron_real_audit_v1').glob('**/semantic_review*/reviewed.jsonl'))
    prior=[];input_hashes={}
    for p in paths:
        prior.extend(r for r in load(p) if r.get('text'))
        input_hashes[str(p.relative_to(ROOT))]=hashlib.sha256(p.read_bytes()).hexdigest()
    compared=[signature(r) for r in prior];eligible=[];rejected=[]
    for row in rows:
        sig=signature(row)
        if any(linked(sig,p) for p in compared):rejected.append(row['id'])
        else:eligible.append(row);compared.append(sig)
    selected=[];senders=Counter()
    for stratum,target in [('action_and_time',20),('action_only',5),('other',5)]:
        taken=0
        for r in eligible:
            if taken==target:break
            if r['sampling_stratum']!=stratum or len(r['text'])>2500 or senders[r['source_sender_hash']]>=2:continue
            selected.append(dict(r,annotation_status='selected_for_assistant_review',split='development_review_candidate'))
            senders[r['source_sender_hash']]+=1;taken+=1
    out.mkdir(parents=True)
    raw=(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in selected)).encode('utf-8')
    (out/'selected.jsonl').write_bytes(raw)
    report=dict(source_rows=len(rows),prior_representations=len(prior),family_screen_rejections=len(rejected),
        after_family_screen=len(eligible),selected_rows=len(selected),
        selected_strata=dict(Counter(r['sampling_stratum'] for r in selected)),
        source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),selected_sha256=hashlib.sha256(raw).hexdigest(),
        input_hashes=input_hashes,reserved_nine_read=False,reserved_sixty_processing='automated comparison only; no assistant display',
        labels_assigned=0,training_eligible=0,final_test=False,
        limitations=['Automated family similarity can miss semantic overlap.',
          'Keyword and length-enriched pilot cannot estimate corpus or real-world urgency prevalence.',
          'No independent human review or verified receipt timestamps.'])
    (out/'selection_audit.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='input_hashes'},indent=2))

if __name__=='__main__':main()
