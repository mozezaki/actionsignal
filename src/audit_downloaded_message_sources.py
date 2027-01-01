"""Stream user-supplied corpora, preserve originals, and select private review candidates."""
import argparse
import csv
import hashlib
import json
import re
import tarfile
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter,defaultdict
from pathlib import Path
from audit_enron_real import parse_message,normalized_key
from audit_nus_real import country_allowed,ACTION,TIME
from prepare_public_real_privacy import prepare

ROOT=Path(__file__).resolve().parents[1]


def digest(path):
    with path.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def load(path):
    return [json.loads(s) for s in path.read_text(encoding='utf-8').splitlines() if s.strip()]


def sql_rows(text):
    """Decode only literal INSERT tuples; never execute SQL or evaluate expressions."""
    escapes={'n':'\n','r':'\r','t':'\t','0':'\0','b':'\b','Z':'\x1a'}
    for match in re.finditer(r'INSERT INTO `new_sms_download` VALUES\s*',text):
        pos=match.end()
        while pos<len(text):
            while text[pos].isspace() or text[pos]==',':pos+=1
            if text[pos]==';':break
            if text[pos]!='(':raise ValueError('Unexpected SQL tuple')
            pos+=1;values=[]
            while True:
                while text[pos].isspace():pos+=1
                if text[pos]=="'":
                    pos+=1;value=[]
                    while True:
                        c=text[pos];pos+=1
                        if c=='\\':
                            c=text[pos];pos+=1;value.append(escapes.get(c,c))
                        elif c=="'":
                            if text[pos]=="'":value.append("'");pos+=1
                            else:break
                        else:value.append(c)
                    value=''.join(value)
                else:
                    start=pos
                    while text[pos] not in ',)':pos+=1
                    value=text[start:pos].strip()
                    if value=='NULL':value=None
                    elif not re.fullmatch(r'-?\d+(?:\.\d+)?',value):raise ValueError('Nonliteral SQL value')
                values.append(value)
                while text[pos].isspace():pos+=1
                if text[pos]==')':pos+=1;break
                if text[pos]!=',':raise ValueError('Unexpected SQL separator')
                pos+=1
            if len(values)!=19:raise ValueError('Unexpected NUS SQL schema')
            yield values


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input-dir',type=Path,required=True)
    parser.add_argument('--out',type=Path,default=ROOT/'data/private/msg_datasets_intake_20270101')
    args=parser.parse_args();base=args.input_dir;out=args.out
    if out.exists():raise FileExistsError('Preserve prior intake')
    out.mkdir(parents=True)
    names=['archive (1).zip','emails.csv','smsCorpus_en_2015.03.09_all.sql','spam_assassin.csv']
    sources={name:dict(bytes=(base/name).stat().st_size,sha256=digest(base/name)) for name in names}
    with zipfile.ZipFile(base/names[0]) as z:
        assert z.namelist()==['emails.csv']
        with z.open('emails.csv') as stream:zip_content_hash=hashlib.file_digest(stream,'sha256').hexdigest()
    zip_duplicate=zip_content_hash==sources['emails.csv']['sha256']
    print(json.dumps(dict(source_hashes_complete=True,zip_duplicates_csv=zip_duplicate)),flush=True)
    # NUS SQL is compared with the existing full XML, without displaying message text.
    with zipfile.ZipFile(ROOT/'data/external/nus_real_audit_v1/source.zip') as z:
        member=next(n for n in z.namelist() if n.endswith('.xml'))
        xml=ET.fromstring(z.read(member))
    xml_bodies={normalized_key(m.findtext('text','').strip()) for m in xml.findall('message')}
    sql_counts=Counter();sql_seen=set();countries=Counter()
    for row in sql_rows((base/names[2]).read_text(encoding='utf-8-sig')):
        sql_counts['rows']+=1;body=row[5] or '';country=row[7] or '';countries[country]+=1
        key=normalized_key(body)
        sql_counts['body_present_in_existing_xml']+=key in xml_bodies
        sql_counts['duplicate_body_rows']+=key in sql_seen;sql_seen.add(key)
        if not country_allowed(country):sql_counts['india_or_unknown_country']+=1
        else:sql_counts['country_eligible']+=1
    print(json.dumps(dict(nus_sql=dict(sql_counts))),flush=True)
    # Compare the flattened SpamAssassin CSV with the official ham archives already held locally.
    raw_ham=set()
    for path in sorted((ROOT/'data/external/spamassassin_real_audit_v1').glob('*.tar.bz2')):
        with tarfile.open(path,'r:bz2') as tar:
            for member in tar:
                if member.isfile() and re.match(r'^\d+\.',Path(member.name).name):
                    raw=tar.extractfile(member).read()
                    raw_ham.add(normalized_key(raw.decode('utf-8',errors='replace')))
    csv.field_size_limit(64*1024*1024)
    spam_counts=Counter();spam_seen=set()
    with (base/names[3]).open(encoding='utf-8-sig',newline='') as f:
        for row in csv.DictReader(f):
            spam_counts['rows']+=1;spam_counts['target_'+row['target']]+=1
            key=normalized_key(row['text']);spam_counts['duplicate_text_rows']+=key in spam_seen;spam_seen.add(key)
            spam_counts['exact_flattened_match_to_official_ham']+=key in raw_ham
            if row['target']=='0':spam_counts['target0_exact_official_ham_matches']+=key in raw_ham
    print(json.dumps(dict(spam_csv=dict(spam_counts))),flush=True)
    # Seen and reserved mailbox groups are excluded from this fresh development review selection.
    enron=ROOT/'data/external/enron_real_audit_v1'
    ledger=load(enron/'development_exposure.jsonl')
    cross=load(ROOT/'data/external/sappelli_enron_audit_v1/development_exposure.jsonl')
    seen_ids={r['id'] for r in ledger}
    screen=load(enron/'cached_screen_v1/screening_candidates.jsonl')
    seen_rows=[r for r in screen if r['id'] in seen_ids]+load(enron/'prefix_fit30.jsonl')
    reserved=load(ROOT/'data/private/fresh_public_review_v1/source_records.jsonl')
    blocked_mailboxes={r['source_mailbox'] for r in seen_rows+reserved if r.get('source_mailbox')}
    body_hashes={r['body_sha256'] for r in ledger+cross if r.get('body_sha256')}
    message_ids={r['source_message_id'] for r in ledger+cross if r.get('source_message_id')}
    for relative in ['data/private/development36_adjudicated_v1.jsonl','data/private/final_review_round1.jsonl',
                     'data/private/additional_real_ai_review_v1/reviewed.jsonl',
                     'data/private/dot_email_intake_v1/assistant_review_20270101/reviewed.jsonl']:
        body_hashes.update(normalized_key(r['text']) for r in load(ROOT/relative))
    body_hashes.update(normalized_key(r['text']) for r in seen_rows+reserved)
    counts=Counter();seen=set();pools=defaultdict(list);mailboxes=set()
    dispositions=out/'enron_dispositions.csv'
    with (base/'emails.csv').open(encoding='utf-8-sig',newline='') as f,dispositions.open('w',newline='',encoding='utf-8') as dest:
        writer=csv.writer(dest);writer.writerow(['source_row','source_id','disposition'])
        for number,item in enumerate(csv.DictReader(f),1):
            counts['raw_rows']+=1
            name='maildir/'+item['file'].strip('/')
            raw=item['message'].encode('utf-8')
            row=None
            if len(raw)>64000:reason='raw_length_excluded'
            else:
                try:row=parse_message(raw,name)
                except (ValueError,LookupError,UnicodeError,TypeError):row=None
                reason='format_or_body_length_excluded'
            if row is not None:
                key=normalized_key(row['text']);owner=row['source_mailbox'];mailboxes.add(owner)
                if key in seen:reason='exact_body_duplicate'
                elif owner in blocked_mailboxes:reason='seen_or_reserved_mailbox_group'
                elif key in body_hashes or row.get('source_message_id') in message_ids:reason='known_exposure_or_reserved_body'
                elif re.search(r'\b(india|indian|rupees?|inr|hdfc|icici|paytm|upi)\b',row['text'],re.I):reason='india_content_flag'
                else:
                    reason='eligible_unreviewed'
                    # Current-message ranking excludes visibly quoted/replied sections, not the stored body.
                    current=re.split(r'(?m)^\s*>|^-----Original Message-----|^On .+wrote:',row['text'],maxsplit=1)[0]
                    bucket=('action_and_time' if TIME.search(current) else 'action_only') if ACTION.search(current) else 'other'
                    row.update(source='user_supplied_enron_csv',source_revision='CSV release attribution not independently verified',
                        source_csv_row=number,sampling_stratum=bucket,development_exposed=False,assistant_semantic_review=False,
                        human_approved=False,public_release_approved=False,country_origin_verified=False)
                    counts['eligible_'+bucket]+=1
                    rank=hashlib.sha256(('desktop-intake-v1:'+row['id']).encode()).hexdigest()
                    pool=pools[(bucket,owner)];pool.append((rank,row));pool.sort(key=lambda x:x[0]);del pool[10:]
                seen.add(key)
            counts[reason]+=1;writer.writerow([number,row['id'] if row else '',reason])
            if number%50000==0:print(json.dumps(dict(enron_rows_scanned=number,eligible=counts['eligible_unreviewed'])),flush=True)
    selected=[]
    for bucket,target in [('action_and_time',180),('action_only',60),('other',30)]:
        owners=sorted({owner for b,owner in pools if b==bucket},key=lambda o:hashlib.sha256(o.encode()).hexdigest())
        choices=[pools[(bucket,owner)][i][1] for i in range(10) for owner in owners if len(pools[(bucket,owner)])>i]
        selected.extend(choices[:target])
    (out/'enron_selected_source.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in selected),encoding='utf-8')
    prepared=[prepare(r)[0] for r in selected]
    data=''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in prepared).encode('utf-8')
    (out/'enron_review_candidates.jsonl').write_bytes(data)
    report=dict(stage='downloaded_sources_automated_intake',sources=sources,zip_is_duplicate=zip_duplicate,
        nus_sql=dict(sql_counts),spam_assassin_csv=dict(spam_counts),enron=dict(counts),
        enron_mailboxes_in_length_eligible_rows=len(mailboxes),blocked_seen_or_reserved_mailboxes=len(blocked_mailboxes),
        selected_candidates=len(selected),selected_strata=dict(Counter(r['sampling_stratum'] for r in selected)),
        selected_mailboxes=len({r['source_mailbox'] for r in selected}),candidate_sha256=hashlib.sha256(data).hexdigest(),
        accepted_urgency_labels=0,new_semantic_review=False,verified_receipt_times=0,final_test_rows=0,
        reserved_nine_read=False,reserved_sixty_processing='automated body/group comparison only',
        runner_sha256=digest(Path(__file__)),limitations=[
            'All original user files are unchanged; ZIP content is checked without extracting paths.',
            'Spam labels are never mapped to urgency labels; source label meaning requires provenance.',
            'NUS SQL was parsed as literals only, not executed.',
            'Seen/reserved mailbox exclusions are conservative and do not prove semantic independence.',
            'Selection is enriched by action/time keywords, not an estimate of natural prevalence.',
            'India-content matching is not verified country metadata for email.',
            'CSV release/license attribution remains provisional; text stays private.',
            'Automatic redaction is incomplete; selected candidates still need semantic and privacy review.'])
    (out/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    (ROOT/'results/downloaded_message_sources_20270101.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2),flush=True)


if __name__=='__main__':main()
