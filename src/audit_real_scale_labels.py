"""Join private model annotations, flag weaknesses, and publish body-free totals."""
import argparse,csv,hashlib,json,re
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def load(p):return [json.loads(s) for s in p.read_text(encoding='utf-8').splitlines() if s.strip()]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def normalized(text):return ' '.join(text.lower().split())
def flags(row,pred):
    text=row.get('subject','')+' '+row['text'];reason=pred.get('reason') or '';found=[]
    if re.search(r'cancel(?:led|ed|lation)|reschedul',text,re.I):found.append('cancellation_or_reschedule_check')
    if pred.get('label')=='urgent' and not re.search(r'\b(asap|immediat\w*|right now|at once|straight away|urgent\w*)\b',text,re.I):found.append('urgent_without_explicit_immediate_phrase')
    if pred.get('label')=='unclear' and re.search(r'(?:no|without|lacks?)(?: any| a| specific)? required (?:action|task)|confirmation of attendance',reason,re.I):found.append('possible_informational_message_mislabeled_unclear')
    if re.search(r'[\u3400-\u9fff\u0600-\u06ff\u0900-\u097f]',text):found.append('mixed_language_check')
    if re.search(r'\b(password|passcode|username|account number|bank account|routing number)\b',text,re.I):found.append('credential_or_account_privacy_check')
    if re.search(r'\b(cancer|pregnan\w*|surgery|diagnos\w*|sexual|suicid\w*)\b',text,re.I):found.append('sensitive_content_check')
    return found

def main():
    p=argparse.ArgumentParser();p.add_argument('--pool',type=Path,required=True);p.add_argument('--screen',type=Path,required=True);a=p.parse_args()
    rows=load(a.pool/'candidates.jsonl');preds=load(a.screen/'predictions.jsonl')
    manifest=json.loads((a.screen/'manifest.json').read_text(encoding='utf-8'))
    completed=json.loads((a.screen/'summary.json').read_text(encoding='utf-8'))
    if digest(a.pool/'candidates.jsonl')!=manifest['candidate_sha256']:raise ValueError('Pool hash mismatch')
    if digest(a.screen/'predictions.jsonl')!=completed['predictions_sha256']:raise ValueError('Prediction hash mismatch')
    if len(rows)!=len(preds) or [r['id'] for r in rows]!=[r['id'] for r in preds]:raise ValueError('Incomplete or mismatched predictions')
    if len({r['id'] for r in rows})!=len(rows):raise ValueError('Duplicate IDs')
    out=a.screen/'audit'
    if out.exists():raise FileExistsError('Preserve completed audit')
    out.mkdir()
    seen={};joined=[]
    for row,pred in zip(rows,preds):
        r=dict(row);r.update({k:pred.get(k) for k in ['label','domain','language','reason','quality','decision']})
        r['audit_flags']=flags(row,pred)
        key=normalized(r['text'])
        if key in seen:r['audit_flags'].append('duplicate_after_redaction');r['duplicate_of']=seen[key]
        else:seen[key]=r['id']
        r.update(local_model_reviewed=True,assistant_semantic_review=False,human_approved=False,
            training_eligible=False,final_test_eligible=False,generation_input_allowed=False,
            annotation_status='local_model_suggested_pending_validation',split='development_only',development_exposed=True)
        r['review_queue']='excluded_or_held_by_model' if r['decision']!='keep' else ('flagged_for_review' if r['audit_flags'] else 'provisional_unflagged')
        joined.append(r)
    (out/'annotated.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in joined),encoding='utf-8')
    fields=['id','source','source_group','subject','text','received_at','label','domain','quality','reason','review_queue','audit_flags','annotation_status','human_approved','training_eligible','final_test_eligible','generation_input_allowed']
    with (out/'real_messages_3000.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for r in joined:
            values={k:json.dumps(r[k]) if isinstance(r.get(k),list) else r.get(k,'') for k in fields}
            values={k:("'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) else v) for k,v in values.items()}
            w.writerow(values)
    # This ledger records model exposure only; it never claims assistant/human reading.
    exposure=[dict(id=r['id'],source_group=r['source_group'],body_sha256=hashlib.sha256(r['text'].encode()).hexdigest(),exposure_type='local_model_annotation',model=manifest['model'],assistant_semantic_review=False,human_approved=False) for r in joined]
    (out/'development_exposure.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in exposure),encoding='utf-8')
    # Select reproducible full-text audit cases across both corpora and all decisions/labels.
    groups={}
    for r in joined:groups.setdefault((r['source'],r.get('label'),r['review_queue']),[]).append(r)
    selected={}
    for key,pool in sorted(groups.items(),key=lambda kv:str(kv[0])):
        for r in sorted(pool,key=lambda r:hashlib.sha256(('audit-v1:'+r['id']).encode()).hexdigest())[:6]:selected[r['id']]=r
    # Every model-urgent row is audited, since false urgency is a known pilot failure.
    for r in joined:
        if r.get('label')=='urgent':selected[r['id']]=r
    (out/'assistant_audit_selection.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in selected.values()),encoding='utf-8')
    report=dict(real_source_rows=len(joined),source_counts=dict(Counter(r['source'] for r in joined)),
        model=manifest['model'],revision=manifest['revision'],inference_parts=manifest.get('parts'),model_decisions=dict(Counter(r['decision'] for r in joined)),
        provisional_keep_labels=dict(Counter(r['label'] for r in joined if r['decision']=='keep')),
        review_queues=dict(Counter(r['review_queue'] for r in joined)),flag_counts=dict(Counter(f for r in joined for f in r['audit_flags'])),
        exact_unique_redacted_bodies=len(seen),assistant_audit_selected=len(selected),assistant_audit_completed=False,
        candidate_sha256=manifest['candidate_sha256'],predictions_sha256=completed['predictions_sha256'],
        annotated_sha256=digest(out/'annotated.jsonl'),csv_sha256=digest(out/'real_messages_3000.csv'),
        runner_sha256=digest(Path(__file__)),human_approved=0,training_rows_added=0,final_test_rows_added=0,
        limitations=['Keep labels are local-model suggestions, not accepted training labels or independent gold.',
            'Unflagged does not mean correct or privacy-cleared. Known pilot semantic errors remain possible.',
            'This is an enriched historical English SMS/email development pool, not a representative modern notification test.',
            'All bodies and per-row predictions remain private; receipt times are unverified.',
            'Assistant audit selection is not completion; stratified sampling cannot establish population accuracy without weighting.'])
    for path in [out/'summary.json',ROOT/'results/real_scale_label_screen.json']:path.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
