"""Screen a complete official Enron archive without extracting archive paths."""
import argparse
import collections
import email.policy
from email.parser import BytesParser
from email.utils import parsedate_to_datetime
import hashlib
import json
import re
import tarfile
import unicodedata
from pathlib import Path
from audit_nus_real import ACTION, TIME

def normalized_key(text):
    return hashlib.sha256(' '.join(unicodedata.normalize('NFKC',text).casefold().split()).encode()).hexdigest()

def partial_end(error):
    return isinstance(error,EOFError) or (isinstance(error,tarfile.ReadError) and str(error)=='unexpected end of data')

def archive_members(tar, allow_incomplete, counters):
    try:
        yield from tar
    except (EOFError,tarfile.ReadError) as error:
        if not allow_incomplete or not partial_end(error):raise
        counters['incomplete_stream_end']=1

def parse_message(raw, member_name):
    msg=BytesParser(policy=email.policy.default).parsebytes(raw)
    if msg.is_multipart() or msg.get_content_type()!='text/plain':
        return None
    text=msg.get_content()
    if not isinstance(text,str) or not 40<=len(text.strip())<=4000:
        return None
    text=text.strip(); subject=str(msg.get('Subject',''))
    date=str(msg.get('Date','')); sent=None
    try:
        parsed=parsedate_to_datetime(date)
        sent=parsed.isoformat() if parsed.tzinfo is not None else None
    except (TypeError,ValueError,OverflowError):
        pass
    parts=member_name.split('/')
    owner=parts[1] if len(parts)>2 and parts[0]=='maildir' else 'unknown'
    joined=subject+' '+text
    bucket=('action_and_time' if TIME.search(joined) else 'action_only') if ACTION.search(joined) else 'other'
    return dict(id='enron_'+hashlib.sha256(member_name.encode()).hexdigest()[:20],
        source_type='public_real_candidate',source='CMU Enron 2015-05-07',
        archive_member=member_name,source_mailbox=owner,source_raw_sha256=hashlib.sha256(raw).hexdigest(),
        source_message_id=str(msg.get('Message-ID','')).strip() or None,
        subject=subject,text=text,source_date_header=date,source_sent_at=sent,received_at=None,
        language='en_candidate',label=None,annotation_status='unreviewed',split='unassigned',
        training_eligible=False,generation_input_allowed=False,sampling_stratum=bucket,
        qa_flags=['privacy_review_required','thread_and_scope_review_required','receipt_time_unverified']+
            (['replacement_character'] if '\ufffd' in text else []))

def was_exposed(row, ids, bodies, raw_hashes, message_ids):
    return (row['id'] in ids or normalized_key(row['text']) in bodies or row['source_raw_sha256'] in raw_hashes
            or bool(row.get('source_message_id') and row['source_message_id'] in message_ids))

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--source',type=Path,default=Path('data/external/enron_real_audit_v1'))
    p.add_argument('--out',type=Path,default=Path('data/external/enron_real_audit_v1/screen_v1'))
    p.add_argument('--allow-incomplete',action='store_true',help='Explicitly permit a declared partial archive for development screening only')
    p.add_argument('--exposure-manifest',type=Path,help='Additional reviewed-message ledger; an explicit missing path is an error')
    p.add_argument('--cross-release-exposure-manifest',type=Path,help='Message-ID exposure from another release; defaults to the local Sappelli review ledger when present')
    a=p.parse_args()
    if a.out.exists():raise FileExistsError('Use a fresh directory to preserve prior outputs')
    manifest=json.loads((a.source/'source_manifest.json').read_text(encoding='utf-8'))
    incomplete=manifest.get('incomplete',False)
    if incomplete and not a.allow_incomplete:raise ValueError('Partial source requires --allow-incomplete')
    if a.allow_incomplete and not incomplete:raise ValueError('Partial flag requires declared incomplete manifest')
    archive=a.source/manifest.get('archive_filename','enron_mail_20150507.tar.gz')
    with archive.open('rb') as f:
        digest=hashlib.file_digest(f,'sha256').hexdigest()
    if digest!=manifest['sha256']:raise ValueError('Archive hash mismatch')
    exposure_path=a.source/'prefix_fit30.jsonl'
    exposed_rows=[json.loads(line) for line in exposure_path.read_text(encoding='utf-8').splitlines() if line.strip()] if exposure_path.exists() else []
    exposed_ids={row['id'] for row in exposed_rows}
    exposed_bodies={normalized_key(row['text']) for row in exposed_rows}
    ledger_path=a.exposure_manifest or a.source/'development_exposure.jsonl'
    if a.exposure_manifest and not ledger_path.exists():raise FileNotFoundError(ledger_path)
    ledger=[json.loads(line) for line in ledger_path.read_text(encoding='utf-8').splitlines() if line.strip()] if ledger_path.exists() else []
    cross_path=a.cross_release_exposure_manifest or Path(__file__).resolve().parents[1]/'data/external/sappelli_enron_audit_v1/development_exposure.jsonl'
    if a.cross_release_exposure_manifest and not cross_path.exists():raise FileNotFoundError(cross_path)
    cross_ledger=[json.loads(line) for line in cross_path.read_text(encoding='utf-8').splitlines() if line.strip()] if cross_path.exists() else []
    ledger+=cross_ledger
    exposed_ids.update(row['id'] for row in ledger)
    exposed_bodies.update(row['body_sha256'] for row in ledger if row.get('body_sha256'))
    exposed_raw={row['raw_sha256'] for row in ledger if row.get('raw_sha256')}
    exposed_message_ids={row['source_message_id'] for row in ledger if row.get('source_message_id')}
    counters=collections.Counter();seen=set();pools=collections.defaultdict(list)
    strata=collections.Counter();owners=set()
    with tarfile.open(archive,mode='r|gz') as tar:
        for member in archive_members(tar,incomplete,counters):
            if not member.isfile():continue
            counters['archive_files']+=1
            if counters['archive_files']%50000==0:
                print(json.dumps({'files_scanned':counters['archive_files']}),flush=True)
            if not 0<member.size<=64000:
                counters['raw_size_excluded']+=1;continue
            try:raw=tar.extractfile(member).read()
            except (EOFError,tarfile.ReadError) as error:
                if not incomplete or not partial_end(error):raise
                counters['incomplete_stream_end']=1;break
            try:row=parse_message(raw,member.name)
            except (ValueError,LookupError,UnicodeError,TypeError):
                counters['parse_failures']+=1;continue
            if row is None:
                counters['format_or_length_excluded']+=1;continue
            key=normalized_key(row['text'])
            row['development_exposed']=was_exposed(row,exposed_ids,exposed_bodies,exposed_raw,exposed_message_ids)
            if row['development_exposed']:
                row['qa_flags'].append('suitability_pilot_exposed_not_independent_test')
            if key in seen:
                counters['exact_body_duplicates_removed']+=1;continue
            seen.add(key);counters['unique_length_eligible']+=1
            bucket=row['sampling_stratum'];owner=row['source_mailbox']
            strata[bucket]+=1;owners.add(owner)
            rank=hashlib.sha256(('42:'+row['id']).encode()).hexdigest()
            pool=pools[(bucket,owner)];pool.append((rank,row,raw));pool.sort(key=lambda x:x[0])
            del pool[5:]
    selected=[]
    for bucket,target in [('action_and_time',300),('action_only',150),('other',50)]:
        pool=[item for (b,owner),items in pools.items() if b==bucket for item in items]
        # Round-robin randomized mailboxes before taking second samples, preventing a few owners dominating.
        owner_order=sorted({item[1]['source_mailbox'] for item in pool},key=lambda v:hashlib.sha256(('42:'+v).encode()).hexdigest())
        choices=[]
        for i in range(5):
            for owner in owner_order:
                group=pools[(bucket,owner)]
                if len(group)>i:choices.append(group[i])
        selected+=choices[:target]
    a.out.mkdir(parents=True);(a.out/'raw_selected').mkdir()
    for rank,row,raw in selected:
        (a.out/'raw_selected'/(row['id']+'.eml')).write_bytes(raw)
    rows=[row for rank,row,raw in selected]
    (a.out/'screening_candidates.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),encoding='utf-8')
    summary=dict(source_url=manifest['url'],source_release=manifest['release'],source_sha256=digest,
        source_incomplete=incomplete,status='partial_archive_development_screen_only' if incomplete else 'complete_archive_screen',
        counters=dict(counters),eligible_strata=dict(strata),eligible_mailboxes=len(owners),
        sampled_rows=len(rows),sampled_strata=dict(collections.Counter(r['sampling_stratum'] for r in rows)),
        sampled_mailboxes=len({r['source_mailbox'] for r in rows}),
        sampled_aware_sent_dates=sum(r['source_sent_at'] is not None for r in rows),
        sampled_development_exposed=sum(r['development_exposed'] for r in rows),
        exposure_manifest_sha256=hashlib.sha256(exposure_path.read_bytes()).hexdigest() if exposure_path.exists() else None,
        additional_exposure_manifest_sha256=hashlib.sha256(ledger_path.read_bytes()).hexdigest() if ledger_path.exists() else None,
        cross_release_exposure_sha256=hashlib.sha256(cross_path.read_bytes()).hexdigest() if cross_path.exists() else None,
        cross_release_exposure_rows=len(cross_ledger),
        verified_receipt_times=0,approved_urgency_labels=0,accepted_training_rows=0,
        runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        limitations=(['Incomplete cached archive prefix; mailbox coverage is archive-order biased.'] if incomplete else [])+['Enriched sample of short plain-text emails, not representative prevalence.',
            'Exact duplicates removed globally; first archive occurrence determines mailbox attribution.',
            'Near duplicates, copied threads and template families still require review.',
            'Date header is sender-supplied sent time, never asserted to be receipt time.',
            'Old public corporate emails may be in model pretraining; not modern notification evidence.',
            'All message text and raw selected emails remain local and excluded from generation.'])
    (a.out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(summary,indent=2),flush=True)

if __name__=='__main__':main()
