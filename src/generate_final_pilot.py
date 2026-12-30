"""Resumable, local-only generation pilot. Never approves generated labels.

Generate60 candidates first; mass generation is intentionally not exposed here.
The plan contains no private notifications. Keep raw local logs out of GitHub.
"""
import argparse,hashlib,json,re,time,urllib.request
from pathlib import Path
from collections import defaultdict
SYSTEM='''Write fictional legitimate Hebrew or English notification messages for an urgency research pilot. Use no real personal information, URLs, phone numbers, account IDs, scams, verification codes, or clinical advice. A message is urgent only if action is required within48 hours of receipt or explicitly now/ASAP; optional or resolved/no-action notices are non_urgent, as are clearly later deadlines; insufficient action/timing context is unclear. Judge using the given receipt time. Use natural varied SMS/email style, not label words or repeated filler. Each text should be40-450 characters. For unclear examples do not invent facts that resolve the ambiguity. Return exactly three rows with the requested IDs, each containing id, subject, text and a literal evidence substring. Do not return analysis or explanations. These are synthetic candidates for human review.'''
def api(path,data=None):
    req=urllib.request.Request('http://127.0.0.1:11434'+path,data=json.dumps(data).encode() if data is not None else None,headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=180) as r:return json.load(r)
def sha(data):return hashlib.sha256(data).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument('--specs',type=Path,required=True);p.add_argument('--model',required=True);p.add_argument('--run',type=Path,required=True);a=p.parse_args()
    specs=[json.loads(s) for s in a.specs.read_text().splitlines() if s.strip()]
    groups=defaultdict(list)
    # Indices0,11,...99 span both languages, all domains and all four focus types.
    for r in specs:
        if int(r['scenario_group'].rsplit('_',1)[1]) in [i*11 for i in range(10)]:groups[r['scenario_group']].append(r)
    assert len(groups)==20 and sum(map(len,groups.values()))==60
    info=next(m for m in api('/api/tags')['models'] if m['name']==a.model)
    if info.get('remote_host') or info.get('remote_model') or 'cloud' in a.model.lower():raise ValueError('Installed local model required')
    options={'temperature':0.7,'seed':20261230,'num_ctx':4096,'num_predict':2500}
    manifest={'model':info,'ollama':api('/api/version'),'spec_sha256':sha(a.specs.read_bytes()),'prompt_sha256':sha(SYSTEM.encode()),'options':options,'private_inputs_sent':False,'stage':'60_row_pilot_pending_human_review'}
    a.run.mkdir(parents=True,exist_ok=True);mp=a.run/'manifest.json'
    if mp.exists():
        previous=json.loads(mp.read_text())
        for k in ['spec_sha256','prompt_sha256','options']:assert previous[k]==manifest[k],'Run settings changed: choose fresh run'
        assert previous['model']['digest']==info['digest'],'Model changed: choose fresh run'
    else:mp.write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    item={'type':'object','properties':{k:{'type':'string'} for k in ['id','subject','text','evidence']},'required':['id','subject','text','evidence'],'additionalProperties':False}
    schema={'type':'object','properties':{'rows':{'type':'array','items':item,'minItems':3,'maxItems':3}},'required':['rows'],'additionalProperties':False}
    for group,rs in groups.items():
        output=a.run/(group+'.candidates.jsonl')
        if output.exists():continue
        instruction='Create independent different scenarios.' if rs[0]['arm']=='general' else 'Create a coherent contrastive triple: same underlying situation, changing required action, timing, optionality or missing context to satisfy the three requested labels.'
        payload={'model':a.model,'messages':[{'role':'system','content':SYSTEM},{'role':'user','content':instruction+'\n'+json.dumps(rs)}],'stream':False,'format':schema,'options':options}
        attempt=len(list(a.run.glob(group+'.attempt*.json')))+1;log=a.run/f'{group}.attempt{attempt}.json';started=time.time()
        response=api('/api/chat',payload);log.write_text(json.dumps({'request':payload,'response':response,'seconds':time.time()-started},ensure_ascii=False,indent=2),encoding='utf-8')
        try:
            generated=json.loads(response['message']['content'])['rows'];assert len(generated)==3
            byid={r['id']:r for r in generated};assert set(byid)=={r['id'] for r in rs}
            normalized=set();accepted=[]
            for spec in rs:
                g=byid[spec['id']];t=g['text'];e=g['evidence'];assert isinstance(t,str) and 40<=len(t)<=450
                assert isinstance(g['subject'],str) and isinstance(e,str) and e.strip() and e in t
                assert not re.search(r'[\u3400-\u9fff]',t),'Unexpected language script'
                assert spec['language']!='he' or re.search(r'[\u0590-\u05ff]',t),'Hebrew missing'
                key=' '.join(t.lower().split());assert key not in normalized;normalized.add(key)
                accepted.append(dict(spec,**{k:g[k] for k in ['text','subject','evidence']},proposed_label=spec['requested_label'],label=None,source_type='synthetic',generation_status='generated',annotation_status='proposed',training_eligible=False,qa_status='structural_only',reviewer='',generator_digest=info['digest']))
            output.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in accepted),encoding='utf-8');print(group+':3structurally valid candidates; human review required',flush=True)
        except (ValueError,KeyError,AssertionError,TypeError) as e:
            print(group+':REJECTED '+str(e)+'; inspect saved log before resuming',flush=True);raise
    files=list(a.run.glob('*.candidates.jsonl'));count=sum(len(p.read_text(encoding='utf-8').splitlines()) for p in files)
    print(json.dumps({'generated_candidates':count,'human_approved':0,'training_eligible':0}))
if __name__=='__main__':main()
