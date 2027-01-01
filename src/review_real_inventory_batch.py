"""Prepare and record full-text AI review batches without altering frozen inventories."""
import argparse,hashlib,json
from collections import Counter
from pathlib import Path
from record_remaining_desktop_review import load_decisions
ROOT=Path(__file__).resolve().parents[1]
def load(p):return [json.loads(s) for s in p.read_text(encoding='utf-8').splitlines() if s.strip()]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['prepare','record']);p.add_argument('--input',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--batch-id',required=True);a=p.parse_args()
    if not a.batch_id.replace('_','').isalnum():raise ValueError('Invalid batch id')
    rows=load(a.input)
    if len({r['id'] for r in rows})!=len(rows):raise ValueError('Duplicate input ids')
    if a.mode=='prepare':
        if a.out.exists():raise FileExistsError('Preserve review batch')
        candidates=[r for r in rows if r['label_origin']=='local_model_suggestion' and r['label'] in ['unclear','non_urgent']]
        selected=[]
        for source in ['NUS English 2015 XML','user_supplied_enron_csv']:
            for label in ['unclear','non_urgent']:
                pool=[r for r in candidates if r['source']==source and r['label']==label]
                selected+=sorted(pool,key=lambda r:hashlib.sha256((a.batch_id+':'+r['id']).encode()).hexdigest())[:30]
        a.out.mkdir(parents=True)
        path=a.out/'selected.jsonl';path.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in selected),encoding='utf-8')
        manifest=dict(batch_id=a.batch_id,input_sha256=digest(a.input),selected_sha256=digest(path),rows=len(selected),
            strata=dict(Counter(r['source']+' / '+r['label'] for r in selected)),selection='Up to 30 per source/model-label stratum, ordered by salted id hash',
            intended_review='full supplied text; model labels and reasons hidden in reading tool',human_approved=False)
        (a.out/'selection.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8');print(json.dumps(manifest,indent=2));return
    manifest=json.loads((a.out/'selection.json').read_text(encoding='utf-8'))
    if manifest['input_sha256']!=digest(a.input) or manifest['selected_sha256']!=digest(a.out/'selected.jsonl') or manifest['batch_id']!=a.batch_id:raise ValueError('Input changed')
    chosen=load(a.out/'selected.jsonl');decisions=load_decisions(a.out)
    if len(chosen)!=len(decisions):raise ValueError('Incomplete review')
    target=a.out/'updated_inventory.jsonl'
    if target.exists():raise FileExistsError('Preserve recorded batch')
    references=[];byid={r['id']:r for r in rows}
    if len({r['id'] for r in chosen})!=len(chosen) or any(r!=byid.get(r['id']) for r in chosen):raise ValueError('Selection is not an unchanged input subset')
    for r,(code,domain,reason) in zip(chosen,decisions):
        references.append(dict(id=r['id'],label={'U':'urgent','N':'non_urgent','C':'unclear','E':None,'H':None}[code],
            decision={'E':'exclude','H':'hold'}.get(code,'keep'),domain=domain,reason=reason,
            previous_model_label=r['label'],reviewer_type='assistant_ai',assistant_semantic_review=True,
            human_approved=False,training_eligible=False,final_test_eligible=False,generation_input_allowed=False))
    updates={r['id']:r for r in references};retained=[];deferred=[]
    for r in rows:
        r=dict(r)
        if r['id'] in updates:
            ref=updates[r['id']];r.update(ref,label_origin='assistant_full_text_review',review_batch=a.batch_id,
                annotation_status='assistant_reviewed_development_only',review_queue='assistant_reviewed',
                review_status='assistant_reviewed_development_only',development_exposed=True,
                split='development_only',public_release_approved=False,independent_human_gold=False,
                inventory_disposition='retained' if ref['decision']=='keep' else 'deferred_after_review')
            if ref['decision']!='keep':deferred.append(r);continue
        retained.append(r)
    for name,items in [('assistant_reference',references),('updated_inventory',retained),('deferred',deferred)]:
        (a.out/(name+'.jsonl')).write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in items),encoding='utf-8')
    summary=dict(batch_id=a.batch_id,full_text_reviewed=len(references),batch_labels=dict(Counter(r['label'] for r in references if r['label'])),
        batch_decisions=dict(Counter(r['decision'] for r in references)),label_changes=sum(r['label']!=r['previous_model_label'] for r in references if r['decision']=='keep'),
        transitions=dict(Counter(r['previous_model_label']+' -> '+(r['label'] or r['decision']) for r in references)),
        input_rows=len(rows),retained_rows=len(retained),newly_deferred=len(deferred),
        retained_labels=dict(Counter(r['label'] for r in retained)),retained_label_origins=dict(Counter(r['label_origin'] for r in retained)),
        human_approved=0,training_rows_added=0,final_test_rows_added=0,
        selected_sha256=digest(a.out/'selected.jsonl'),input_sha256=digest(a.input),updated_inventory_sha256=digest(target),
        reference_sha256=digest(a.out/'assistant_reference.jsonl'),runner_sha256=digest(Path(__file__)),
        limitations=['Stratified follow-up review of AI-labeled development data; not a classifier test or representative accuracy estimate.',
            'Assistant AI decisions are not independent human gold; unchanged suggested labels outside the batch remain provisional.',
            'Original inventory and previously delivered exports are preserved. No reserved candidate or synthetic generation input is read.'])
    for path in [a.out/'summary.json',ROOT/'results'/('real_inventory_review_'+a.batch_id+'.json')]:path.write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
