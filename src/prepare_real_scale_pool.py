"""Prepare a private real-source development annotation pool, never a gold test."""
import argparse,csv,hashlib,json,re,zipfile
import xml.etree.ElementTree as ET
from collections import Counter,defaultdict
from pathlib import Path
from audit_enron_real import parse_message,normalized_key
from audit_nus_real import country_allowed,ACTION,TIME
from prepare_public_real_privacy import prepare
ROOT=Path(__file__).resolve().parents[1]
SERVICE=re.compile(r'\b(payment|invoice|account|password|appointment|booking|delivery|renew\w*|expir\w*|deadline|approval|overdue|bill|tax|fine|register|submit|confirm\w*|asap|immediately)\b',re.I)
INDIA=re.compile(r'\b(india|indian|rupees?|inr|hdfc|icici|paytm|upi)\b',re.I)
def load(p):return [json.loads(s) for s in p.read_text(encoding='utf-8').splitlines() if s.strip()]
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def bucket(r):
    text=(r.get('subject') or '')+' '+r['text']
    if SERVICE.search(text):return 'service_or_action'
    if ACTION.search(text):return 'other_action'
    return 'general'
def clean(r):
    r,_=prepare(r)
    for k in ['text','subject']:
        r[k]=re.sub(r'(?im)\b(password|username|user id|passcode)\s*[:=]\s*[^\r\n<]+',r'\1: [CREDENTIAL]',r[k])
        r[k]=re.sub(r'(?i)\b(account|acct|aba)\s*(?:number|no\.?|#)?\s*[:=]?\s*\d{6,}',r'\1 [ACCOUNT]',r[k])
    r.update(source_type='public_real_candidate',review_status='awaiting_local_model_screen',
        received_at=None,receipt_time_verified=False,human_approved=False,assistant_semantic_review=False,
        local_model_reviewed=False,training_eligible=False,generation_input_allowed=False,final_test_eligible=False,
        split='development_annotation_pool',public_release_approved=False,privacy_status='automated_redaction_pending_manual_review')
    return r
def choose(rows,target,cap):
    pools=defaultdict(list)
    for r in rows:pools[(bucket(r),r['source_group'])].append(r)
    for pool in pools.values():pool.sort(key=lambda r:hashlib.sha256(('real-scale-v1:'+r['id']).encode()).hexdigest())
    selected=[];groups=Counter();used=set()
    def take(b,quota):
        owners=sorted({g for k,g in pools if k==b},key=lambda g:hashlib.sha256(g.encode()).hexdigest())
        count=0
        for offset in range(cap):
            for g in owners:
                pool=pools[(b,g)]
                if offset>=len(pool) or groups[g]>=cap:continue
                r=pool[offset]
                if r['id'] in used:continue
                selected.append(r);used.add(r['id']);groups[g]+=1;count+=1
                if count==quota:return
    for b,quota in [('service_or_action',target*6//10),('other_action',target//4),('general',target*15//100)]:take(b,quota)
    for b in ['service_or_action','other_action','general']:
        if len(selected)<target:take(b,target-len(selected))
    return selected
def main():
    p=argparse.ArgumentParser();p.add_argument('--input-dir',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    if a.out.exists():raise FileExistsError('Preserve existing pool')
    priorpaths=[ROOT/x for x in ['data/private/development36_adjudicated_v1.jsonl','data/private/final_review_round1.jsonl','data/private/additional_real_ai_review_v1/reviewed.jsonl','data/private/dot_email_intake_v1/assistant_review_20270101/reviewed.jsonl','data/private/fresh_public_review_v1/source_records.jsonl','data/private/msg_datasets_intake_20270101/enron_selected_source.jsonl']]
    for corpus in ['nus_real_audit_v1','enron_real_audit_v1']:
        priorpaths+=list((ROOT/'data/external'/corpus).glob('**/semantic_review*/reviewed.jsonl'))
    known={normalized_key(r['text']) for p in priorpaths for r in load(p) if r.get('text')}
    reserved=load(ROOT/'data/private/fresh_public_review_v1/source_records.jsonl')
    reserved_nus={r['source_contributor'] for r in reserved if r.get('source_contributor')}
    reserved_enron={r['source_mailbox'] for r in reserved if r.get('source_mailbox')}
    counts=Counter();nus=[];enron=[];seen=set(known)
    source=ROOT/'data/external/nus_real_audit_v1/source.zip'
    with zipfile.ZipFile(source) as z:root=ET.fromstring(z.read(next(n for n in z.namelist() if n.endswith('.xml'))))
    for number,m in enumerate(root.findall('message'),1):
        text=m.findtext('text','').strip();country=m.findtext('source/userProfile/country','');group=m.findtext('source/userProfile/userID','unknown')
        key=normalized_key(text);counts['nus_scanned']+=1
        if not country_allowed(country) or INDIA.search(text):counts['nus_country_or_content_excluded']+=1;continue
        if group in reserved_nus:counts['nus_reserved_group_excluded']+=1;continue
        if not 25<=len(text)<=1200:counts['nus_length_excluded']+=1;continue
        if key in seen:counts['nus_duplicate_or_known']+=1;continue
        seen.add(key)
        profile=m.find('messageProfile')
        nus.append(dict(id='nus_scale_'+hashlib.sha256((str(number)+':'+key).encode()).hexdigest()[:20],
            original_source_id=m.get('id'),source_row=number,source='NUS English 2015 XML',source_country=country,
            source_group='nus:'+group,source_contributor=group,text=text,subject='',language='en_source_claim',
            source_message_time=profile.get('time') if profile is not None else None,source_sent_at=None,sampling_stratum=''))
    print(json.dumps({'nus_eligible':len(nus)}),flush=True)
    eligible_rows=set()
    with (ROOT/'data/private/msg_datasets_intake_20270101/enron_dispositions.csv').open(encoding='utf-8',newline='') as f:
        for r in csv.DictReader(f):
            if r['disposition']=='eligible_unreviewed':eligible_rows.add(int(r['source_row']))
    csv.field_size_limit(64*1024*1024)
    with (a.input_dir/'emails.csv').open(encoding='utf-8-sig',newline='') as f:
        for number,item in enumerate(csv.DictReader(f),1):
            if number not in eligible_rows:continue
            r=parse_message(item['message'].encode('utf-8'),'maildir/'+item['file'].strip('/'))
            if r is None:continue
            counts['enron_prior_eligible_scanned']+=1
            if r['source_mailbox'] in reserved_enron:counts['enron_reserved_group_excluded']+=1;continue
            if not 40<=len(r['text'])<=1800:counts['enron_length_excluded']+=1;continue
            key=normalized_key(r['text'])
            if key in seen:counts['enron_duplicate_or_known']+=1;continue
            seen.add(key);r.update(source='user_supplied_enron_csv',source_group='enron:'+r['source_mailbox'],source_csv_row=number,language='en_source_claim')
            enron.append(r)
    selected=choose(nus,1500,80)+choose(enron,1500,35)
    for r in selected:r['sampling_stratum']=bucket(r)
    a.out.mkdir(parents=True)
    (a.out/'source_records.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in selected),encoding='utf-8')
    data=''.join(json.dumps(clean(r),ensure_ascii=False)+'\n' for r in selected).encode('utf-8')
    (a.out/'candidates.jsonl').write_bytes(data)
    report=dict(stage='real_scale_unlabeled_development_pool',selected=len(selected),target=3000,
        sources=dict(Counter(r['source'] for r in selected)),groups=len({r['source_group'] for r in selected}),
        strata=dict(Counter(r['sampling_stratum'] for r in selected)),counters=dict(counts),
        eligible_nus=len(nus),eligible_enron=len(enron),candidate_sha256=hashlib.sha256(data).hexdigest(),
        source_sha256={'nus':digest(source),'enron_csv':digest(a.input_dir/'emails.csv')},
        runner_sha256=digest(Path(__file__)),labels_assigned=0,training_rows_added=0,final_test_rows=0,
        reserved_nine_read=False,reserved_sixty_processing='automated overlap exclusion only',
        limitations=['Selection is enriched, not representative; country metadata and English language claims are not independently verified.',
            'Exact deduplication and reserved contributor/mailbox exclusions do not establish independent semantic families.',
            'No receipt times are verified. All labels will remain AI suggestions until separately validated.',
            'Automatic redaction is incomplete; all texts remain private. No text may become generation input.',
            'Only existing public-real sources are used; no synthetic messages are mixed into this pool.'])
    (a.out/'selection.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    (ROOT/'results/real_scale_pool_selection.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2),flush=True)
if __name__=='__main__':main()
