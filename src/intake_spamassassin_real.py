"""Private, offline intake of official ham partitions. No labels or corpus publication."""
import hashlib
import json
import re
import tarfile
import urllib.request
from collections import Counter
from email import policy
from email.parser import BytesParser
from email.utils import parsedate_to_datetime,parseaddr
from pathlib import Path
from prepare_public_real_privacy import prepare

ROOT=Path(__file__).resolve().parents[1]
FILES=['20030228_easy_ham.tar.bz2','20030228_easy_ham_2.tar.bz2','20030228_hard_ham.tar.bz2']
BASE='https://spamassassin.apache.org/old/publiccorpus/'
ACTION=re.compile(r'\b(please|must|required|need you|submit|confirm|complete|pay|renew|reply|respond|register|cancel|collect|deadline|due)\b',re.I)
TIME=re.compile(r'\b(today|tomorrow|tonight|asap|immediately|within|deadline|by (?:monday|tuesday|wednesday|thursday|friday)|\d+ (?:hours?|minutes?))\b',re.I)
INDIA_CONTENT=re.compile(r'\b(india|indian|rupees?|inr|hdfc|icici|paytm|upi)\b',re.I)

def sha(raw):return hashlib.sha256(raw).hexdigest()
def normalized(text):return ' '.join(text.casefold().split())

def parse(raw,name,partition):
    mail=BytesParser(policy=policy.default).parsebytes(raw)
    part=mail.get_body(preferencelist=('plain',)) if mail.is_multipart() else mail
    if part is None or part.get_content_type()!='text/plain' or part.get_content_disposition()=='attachment':return None
    text=part.get_content()
    if not isinstance(text,str) or not 50<=len(text.strip())<=6000:return None
    text=text.strip();subject=str(mail.get('Subject',''))
    if INDIA_CONTENT.search(subject+' '+text):return None
    sent=None
    try:
        when=parsedate_to_datetime(str(mail.get('Date','')))
        if when.tzinfo:sent=when.isoformat()
    except (TypeError,ValueError,OverflowError):pass
    sender=parseaddr(str(mail.get('From','')))[1].casefold()
    clean_subject=re.sub(r'^(?:(?:re|fw|fwd):\s*)+','',subject,flags=re.I)
    family=sha((sender+'\n'+normalized(clean_subject)).encode())[:20]
    # Ranking only: do not mistake urgency words inside quoted old mail for a current request.
    current=re.split(r'(?m)^\s*>|^-----Original Message-----|^On .+wrote:',text,maxsplit=1)[0]
    action=bool(ACTION.search(current));timing=bool(TIME.search(current))
    return dict(id='sa_'+sha(raw)[:20],source='apache/spamassassin-publiccorpus',
        source_type='public_real_candidate',source_partition=partition,source_member=name,
        source_raw_sha256=sha(raw),source_message_id_sha256=sha(str(mail.get('Message-ID','')).encode()),
        source_sender_hash=sha(sender.encode()),source_family='sa_family_'+family,
        source_date_header=str(mail.get('Date','')),source_sent_at=sent,received_at=None,
        receipt_verification='unverified; raw Received headers retained privately',
        received_header_count=len(mail.get_all('Received',[])),subject=subject,text=text,
        language='en_unverified',label=None,annotation_status='unreviewed',split='unassigned',
        training_eligible=False,generation_input_allowed=False,human_approved=False,
        public_release_approved=False,assistant_semantic_review=False,
        sampling_stratum='action_and_time' if action and timing else 'action_only' if action else 'other',
        source_country='not_supplied',country_content_review_required=True,
        qa_flags=['manual_scope_language_privacy_review_required','receipt_time_unverified']+
                 (['encoding_replacement'] if '\ufffd' in text else []))

def main():
    out=ROOT/'data/external/spamassassin_real_audit_v1'
    out.mkdir(exist_ok=True)
    if (out/'screening_candidates.jsonl').exists():raise FileExistsError('Preserve existing intake')
    sources=[];rows=[];counts=Counter();seen=set()
    for name in FILES:
        path=out/name
        if not path.exists():
            with urllib.request.urlopen(BASE+name,timeout=30) as response:
                raw=response.read(8*1024*1024+1)
            if len(raw)>8*1024*1024 or not raw.startswith(b'BZh'):raise ValueError('Unexpected archive response')
            path.write_bytes(raw)
        raw=path.read_bytes();sources.append(dict(url=BASE+name,bytes=len(raw),sha256=sha(raw)))
        with tarfile.open(path,'r:bz2') as archive:
            for member in archive:
                if not member.isfile() or not re.match(r'^\d+\.',Path(member.name).name):continue
                counts['mail_members']+=1
                if member.size>256000:counts['oversize']+=1;continue
                content=archive.extractfile(member).read()
                try:r=parse(content,member.name,name)
                except (ValueError,TypeError,LookupError,UnicodeError):r=None
                if r is None:counts['format_length_or_content_excluded']+=1;continue
                key=normalized(r['text'])
                if key in seen:counts['exact_body_duplicates']+=1;continue
                seen.add(key);rows.append(r)
        print(json.dumps({'partition_complete':name,'eligible_so_far':len(rows)}),flush=True)
    # Deterministic enriched sample; maximum three messages per sender, one per subject family.
    selected=[];senders=Counter();families=set()
    for stratum,target in [('action_and_time',150),('action_only',75),('other',25)]:
        pool=sorted((r for r in rows if r['sampling_stratum']==stratum),key=lambda r:sha(('sa-pilot-v1:'+r['id']).encode()))
        taken=0
        for r in pool:
            if taken>=target:break
            if senders[r['source_sender_hash']]>=3 or r['source_family'] in families:continue
            selected.append(prepare(r)[0]);families.add(r['source_family']);senders[r['source_sender_hash']]+=1;taken+=1
    def save(path,values):
        raw=(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in values)).encode('utf-8');path.write_bytes(raw);return sha(raw)
    source_hash=save(out/'normalized_candidates.jsonl',rows)
    screen_hash=save(out/'screening_candidates.jsonl',selected)
    report=dict(status='unlabeled_private_intake',sources=sources,counters=dict(counts),
        unique_eligible_rows=len(rows),eligible_strata=dict(Counter(r['sampling_stratum'] for r in rows)),
        screened_rows=len(selected),screened_strata=dict(Counter(r['sampling_stratum'] for r in selected)),
        screened_sender_groups=len(senders),screened_subject_families=len(families),
        normalized_sha256=source_hash,screen_sha256=screen_hash,
        accepted_urgency_labels=0,assistant_semantically_reviewed=0,verified_receipt_times=0,
        generator_input_rows=0,final_test_locked=False,runner_sha256=sha(Path(__file__).read_bytes()),
        limitations=['Ham is a source spam-filter label, not an urgency label.',
          'Historical English email; task/domain fit and urgent yield are not yet established.',
          'Keywords enrich retrieval but do not establish required action or timing.',
          'No extraction of attachments or HTML; no links opened; no messages sent.',
          'Identifier patterns are incomplete; source-country unknown and Indian-content regex is not a verified country filter.',
          'Cross-corpus family/duplicate audit not yet applied.',
          'Original message copyrights remain with senders; bodies kept private.'])
    (out/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    (ROOT/'results/spamassassin_real_intake.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
