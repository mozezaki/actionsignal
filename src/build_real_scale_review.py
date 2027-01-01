"""Build an offline private review page; explicit user decisions export separately."""
import argparse,hashlib,json
from pathlib import Path
PAGE='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ActionSignal — Real message review</title>
<style>body{font:17px system-ui;max-width:1000px;margin:35px auto;padding:0 20px;background:#f3f5f8;color:#182433}h1{font-size:30px}p{line-height:1.5}.panel{background:white;border:1px solid #dce2e9;border-radius:14px;padding:24px;margin:18px 0}button,select,input{font:inherit;padding:10px;margin:4px;border:1px solid #a9b5c4;border-radius:7px}button{cursor:pointer;background:#fff}button.primary{background:#17497b;color:white}#body{white-space:pre-wrap;overflow-wrap:anywhere;line-height:1.6}#meta,#status{color:#4c6075;font-size:14px}.controls{display:flex;flex-wrap:wrap;gap:7px}input{min-width:180px;flex:1}#note{width:95%}h2{font-size:22px}small{line-height:1.4;display:block}</style>
<h1>ActionSignal · Real message review</h1>
<p>Real-source messages with provisional AI labels. Review one message at a time. Your decisions are saved in this browser and exported separately from the AI suggestion.</p>
<small>This file works offline. Text may retain personal details: keep it private. Receipt times are unverified. Reviewing a label does not approve publication, training, or a final-test split.</small>
<section class="panel"><div class="controls"><label>AI label <select id="labelFilter"><option value="">All</option><option>urgent</option><option>non_urgent</option><option>unclear</option></select></label><label>Source <select id="sourceFilter"><option value="">All</option></select></label><label>Review <select id="reviewFilter"><option value="">All</option><option value="pending">Pending</option><option value="done">Reviewed</option></select></label><input id="search" aria-label="Search messages" placeholder="Search subject or message"></div><p id="status"></p><button id="export" class="primary">Save CSV</button><button id="backup">Save decisions backup</button></section>
<article class="panel"><p id="meta"></p><h2 id="subject" dir="auto"></h2><div id="body" dir="auto"></div><hr><p id="suggestion"></p><p id="reason"></p><label>Your decision <select id="decision"><option value="">Not reviewed</option><option value="urgent">Urgent</option><option value="non_urgent">Non-urgent</option><option value="unclear">Unclear</option><option value="hold">Hold for policy/context</option><option value="exclude">Exclude</option></select></label><p><label>Review note <input id="note" placeholder="Optional explanation"></label></p><button id="save" class="primary">Save decision & next</button></article>
<nav><button id="prev">Previous</button><button id="next">Next</button><span id="position"></span></nav>
<section class="panel"><strong>Label rules</strong><p>Urgent: required action explicitly immediately/ASAP, or within 48 hours of verified receipt. Non-urgent: informational, optional, completed, or clearly later. Unclear: potentially required action with essential context missing. An urgent subject or overdue duration alone is insufficient. Cancellation without explicit required action stays on hold.</p></section>
<script id="data" type="application/json">__DATA__</script><script>
'use strict';
const rows=JSON.parse(document.getElementById('data').textContent),key='actionsignal-real-review-__HASH__';
let saved={};try{saved=JSON.parse(localStorage.getItem(key)||'{}')}catch(e){saved={}}
for(const legacy of __LEGACY__){try{const old=JSON.parse(localStorage.getItem('actionsignal-real-review-'+legacy.hash)||'{}');for(const id of legacy.ids){const item=old[id];if(!saved[id]&&item&&['urgent','non_urgent','unclear','hold','exclude'].includes(item.decision)){saved[id]=item}}}catch(e){}}
let filtered=rows,index=0;const el=id=>document.getElementById(id);
for(const source of [...new Set(rows.map(r=>r.source))]){const o=document.createElement('option');o.value=source;o.textContent=source;el('sourceFilter').appendChild(o)}
function apply(){const q=el('search').value.toLowerCase();filtered=rows.filter(r=>(!el('labelFilter').value||r.label===el('labelFilter').value)&&(!el('sourceFilter').value||r.source===el('sourceFilter').value)&&(!el('reviewFilter').value||(el('reviewFilter').value==='done'?!!saved[r.id]:!saved[r.id]))&&((r.subject+' '+r.text).toLowerCase().includes(q)));index=0;show()}
function show(){const r=filtered[index];el('status').textContent=Object.keys(saved).length+' / '+rows.length+' explicitly reviewed · '+filtered.length+' match the filters';el('position').textContent=filtered.length?(index+1)+' / '+filtered.length:'No matching messages';el('save').disabled=!r;el('prev').disabled=!r||index===0;el('next').disabled=!r||index>=filtered.length-1;
if(!r){for(const id of ['meta','subject','body','suggestion','reason'])el(id).textContent='';return}
el('meta').textContent=r.source+' · '+r.id+' · receipt time unverified';el('subject').textContent=r.subject||'(No subject)';el('body').textContent=r.text;el('suggestion').textContent='AI suggestion: '+r.label+' · '+r.label_origin;el('reason').textContent=r.reason||'';el('decision').value=saved[r.id]?.decision||'';el('note').value=saved[r.id]?.note||''}
for(const id of ['labelFilter','sourceFilter','reviewFilter','search'])el(id).addEventListener('input',apply);
el('prev').onclick=()=>{if(index>0)index--;show()};el('next').onclick=()=>{if(index<filtered.length-1)index++;show()};
el('save').onclick=()=>{const r=filtered[index],choice=el('decision').value;if(!r||!choice){alert('Choose a decision first.');return}const update={...saved,[r.id]:{decision:choice,note:el('note').value,reviewed_at:new Date().toISOString()}};try{localStorage.setItem(key,JSON.stringify(update));saved=update}catch(e){alert('Browser storage is unavailable. Export a backup before leaving this page.');saved=update}if(el('reviewFilter').value==='pending')apply();else{if(index<filtered.length-1)index++;show()}};
function download(name,data,type){const u=URL.createObjectURL(new Blob([data],{type})),a=document.createElement('a');a.href=u;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(u),1000)}
function cell(v){let s=String(v??'');if(/^[\\s]*[=+@-]/.test(s))s="'"+s;return '"'+s.replaceAll('"','""')+'"'}
el('backup').onclick=()=>download('ActionSignal_Real_Review_Decisions.json',JSON.stringify({dataset_sha256:'__HASH__',decisions:saved},null,2),'application/json');
el('export').onclick=()=>{const fields=['id','source','source_group','similarity_family','subject','text','received_at','ai_label','label_origin','human_label','human_decision','human_note','human_reviewed_at','training_eligible','final_test_eligible','public_release_approved'];const lines=[fields.map(cell).join(',')];for(const r of rows){const s=saved[r.id]||{},v={...r,ai_label:r.label,human_label:['urgent','non_urgent','unclear'].includes(s.decision)?s.decision:'',human_decision:s.decision||'',human_note:s.note||'',human_reviewed_at:s.reviewed_at||'',training_eligible:false,final_test_eligible:false,public_release_approved:false};lines.push(fields.map(k=>cell(v[k])).join(','))}download('ActionSignal_Real_Messages_Reviewed.csv','\\uFEFF'+lines.join('\\r\\n'),'text/csv;charset=utf-8')};show();
</script></html>'''
def render(rows,digest,legacy=None):
    data=json.dumps(rows,ensure_ascii=False).replace('&','\\u0026').replace('<','\\u003c').replace('>','\\u003e')
    prior=json.dumps(legacy or []).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    return PAGE.replace('__DATA__',data).replace('__HASH__',digest).replace('__LEGACY__',prior)
def main():
    p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    raw=a.input.read_bytes();rows=[json.loads(s) for s in raw.decode('utf-8').splitlines()]
    fields=['id','source','source_group','similarity_family','subject','text','received_at','source_sent_at','source_message_time','label','label_origin','reason']
    rows=[{k:r.get(k) for k in fields} for r in rows]
    if a.out.exists():raise FileExistsError('Preserve existing review page')
    a.out.write_text(render(rows,hashlib.sha256(raw).hexdigest()),encoding='utf-8');print(f'Built offline review for {len(rows)} private messages.')
if __name__=='__main__':main()
