"""Audit only the new final-phase accepted batches; never count historical or raw imports."""
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
BATCHES=['final_assistant_reviewed_v1','briefed_reviewed_v1','assistant_expansion_batch2_v1','assistant_deadline_batch3_v1','assistant_boundary_batch4_v1','controlled_expansion_20270101']

def main():
    rows=[];batches=[]
    for name in BATCHES:
        path=ROOT/f'data/synthetic/{name}/reviewed.jsonl';raw=path.read_bytes()
        batch=[json.loads(s) for s in raw.decode('utf-8').splitlines() if s.strip()]
        if any(r.get('source_type')!='synthetic' or r.get('annotation_status')!='ai_reviewed' or
               r.get('training_eligible') is not True or r.get('human_approved') is not False or
               r.get('reviewer_type')!='ai' or r.get('label') not in {'urgent','non_urgent','unclear'} for r in batch):
            raise ValueError('Unexpected acceptance or attribution flags')
        rows+=batch;batches.append(dict(name=name,rows=len(batch),sha256=hashlib.sha256(raw).hexdigest()))
    if len({r['id'] for r in rows})!=len(rows):raise ValueError('Duplicate IDs')
    if len({' '.join(r['text'].casefold().split()) for r in rows})!=len(rows):raise ValueError('Exact duplicate bodies')
    arms={a:{f:dict(Counter(r[f] for r in rows if r['arm']==a)) for f in ['label','language','domain']} for a in ['general','targeted']}
    if arms['general']!=arms['targeted']:raise ValueError('Unmatched cumulative arms')
    report=dict(new_accepted_training_rows=len(rows),target=2400,remaining=2400-len(rows),
                human_approved=0,batches=batches,arms=arms,
                historical210_included=False,public_synthetic_imports_included=False,
                final_test_used=False,latest_completed_model_pilot_training_rows=2400,
                limitations=['AI self-review, not independent human gold.',
                             'Matched arm distributions do not establish scenario independence.',
                             'Generation methods differ by batch; retain matched method strata.',
                             '2088 rows use 50 bilingual scenario definitions with controlled rendering; not independent situations.',
                             'New batch review covers bank/rules plus exhaustive automated checks, not individual semantic review.'])
    (ROOT/'results/new_synthetic_inventory.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
