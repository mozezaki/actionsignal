"""Conservative real development inventory; no promotion to training or gold labels."""
import argparse,csv,hashlib,json
from collections import Counter,defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def load(p):return [json.loads(s) for s in p.read_text(encoding='utf-8').splitlines() if s.strip()]
def main():
    p=argparse.ArgumentParser();p.add_argument('--pool',type=Path,required=True);p.add_argument('--screen',type=Path,required=True);a=p.parse_args()
    rows=load(a.screen/'audit/annotated.jsonl')
    refs={r['id']:r for r in load(a.pool/'quality_review/assistant_reference.jsonl')}
    focused=load(a.pool/'urgency_review/assistant_reference.jsonl')
    if any(r['id'] in refs for r in focused):raise ValueError('Review samples overlap')
    refs.update({r['id']:r for r in focused})
    urgent_checks=load(a.pool/'model_urgent_review/assistant_reference.jsonl')
    if any(r['id'] in refs for r in urgent_checks):raise ValueError('Urgent review overlaps earlier annotations')
    refs.update({r['id']:r for r in urgent_checks})
    families={r['id']:r for r in load(a.pool/'family_audit/families.jsonl')}
    withdrawn={r['id'] for r in json.loads((a.pool/'publisher_withdrawal_matches.json').read_text(encoding='utf-8'))['new_pool']}
    groups=defaultdict(list);excluded=Counter();allrows=[]
    for r in rows:
        r=dict(r);r.update({k:families[r['id']][k] for k in ['similarity_family','family_size','reserved_similarity_hold']})
        ref=refs.get(r['id'])
        r['label_origin']='local_model_suggestion'
        if ref:
            r.update(label=ref['label'],domain=ref['domain'],decision=ref['decision'],reason=ref['reason'],assistant_semantic_review=True,label_origin='assistant_full_text_review')
        if r['id'] in withdrawn:reason='publisher_withdrawn_path'
        elif r['reserved_similarity_hold']:reason='reserved_similarity_component'
        elif r['decision']!='keep':reason='model_or_assistant_exclude_hold_invalid'
        elif not ref and r['audit_flags']:reason='unresolved_automated_review_flag'
        else:reason=None
        if reason:excluded[reason]+=1;r['inventory_disposition']=reason
        else:groups[r['similarity_family']].append(r)
        allrows.append(r)
    selected=[]
    for family,members in sorted(groups.items()):
        members.sort(key=lambda r:(not r['assistant_semantic_review'],hashlib.sha256(r['id'].encode()).hexdigest()))
        selected.append(members[0]);members[0]['inventory_disposition']='provisional_development_representative'
        for r in members[1:]:r['inventory_disposition']='similarity_family_alternative';excluded['similarity_family_alternative']+=1
    out=a.pool/'provisional_inventory'
    out.mkdir(exist_ok=False)
    for name,items in [('real_messages',selected),('all_dispositions',allrows)]:
        (out/(name+'.jsonl')).write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in items),encoding='utf-8')
    fields=['id','source','source_group','similarity_family','subject','text','received_at','receipt_time_verified','source_sent_at','source_message_time','label','label_origin','reason','domain','language','assistant_semantic_review','human_approved','training_eligible','final_test_eligible','generation_input_allowed','public_release_approved','privacy_status']
    with (out/'real_messages.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for r in selected:
            values={k:r.get(k,'') for k in fields}
            values={k:("'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) else v) for k,v in values.items()};w.writerow(values)
    assert len(selected)+sum(excluded.values())==len(rows)
    assert all(r['training_eligible'] is False and r['human_approved'] is False and r['final_test_eligible'] is False for r in selected)
    summary=dict(source_pool_rows=len(rows),provisional_real_representatives=len(selected),target=2000,target_count_met=len(selected)>=2000,
        labels=dict(Counter(r['label'] for r in selected)),sources=dict(Counter(r['source'] for r in selected)),
        label_origins=dict(Counter(r['label_origin'] for r in selected)),excluded_or_deferred=dict(excluded),
        human_approved=0,training_rows_added=0,final_test_rows_added=0,
        selected_sha256=hashlib.sha256((out/'real_messages.jsonl').read_bytes()).hexdigest(),
        csv_sha256=hashlib.sha256((out/'real_messages.csv').read_bytes()).hexdigest(),
        runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        limitations=['The count target concerns real-source provisional development examples, not validated gold labels.',
            'Labels are predominantly local AI suggestions. Full-text assistant review is explicitly identified per row.',
            'One representative per detected similarity component does not certify semantic independence.',
            'Receipt times are unverified; known language, privacy, domain-shift and annotation limitations remain.',
            'No privacy clearance or redistribution permission is implied; all text stays private.',
            'Reserved-similarity exclusions and quality filtering enrich the sample; label proportions are not population prevalence.'])
    for path in [out/'summary.json',ROOT/'results/real_scale_provisional_inventory.json']:path.write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
