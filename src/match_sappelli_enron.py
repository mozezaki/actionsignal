"""Read a pinned SQL dump as data and retrieve concordant-reply annotation candidates."""
import csv
import gzip
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
EXPECTED_HEADER='INSERT INTO `message` (`mid`, `sender`, `date`, `message_id`, `subject`, `body`, `folder`) VALUES'


def parse_tuple(line):
    """Parse the release's quoted SQL values without executing SQL or expressions."""
    text=line.strip()
    if not text.startswith('(') or not text.endswith(('),',');')):raise ValueError('Unexpected tuple boundary')
    text=text[1:-2];out=[];i=0
    escapes={'0':'\0','n':'\n','r':'\r','t':'\t','b':'\b','Z':'\x1a',"'":"'",'"':'"','\\':'\\','%':'\\%','_':'\\_'}
    while i<len(text):
        while i<len(text) and text[i].isspace():i+=1
        if i>=len(text):raise ValueError('Empty trailing field')
        if text[i]=="'":
            i+=1;chars=[];closed=False
            while i<len(text):
                ch=text[i];i+=1
                if ch=='\\':
                    if i>=len(text) or text[i] not in escapes:raise ValueError('Unknown SQL escape')
                    chars.append(escapes[text[i]]);i+=1
                elif ch=="'":
                    if i<len(text) and text[i]=="'":chars.append("'");i+=1
                    else:closed=True;break
                else:chars.append(ch)
            if not closed:raise ValueError('Unclosed SQL string')
            out.append(''.join(chars))
        else:
            start=i
            while i<len(text) and text[i]!=',':i+=1
            value=text[start:i].strip()
            if value=='NULL':out.append(None)
            elif re.fullmatch(r'-?\d+',value):out.append(int(value))
            else:raise ValueError('Unsupported unquoted value')
        while i<len(text) and text[i].isspace():i+=1
        if i<len(text):
            if text[i]!=',':raise ValueError('Expected field separator')
            i+=1
    return out


def main():
    source=ROOT/'data/external/enron_mysql_audit_v1'
    out=ROOT/'data/external/sappelli_enron_audit_v1/matched_v1'
    if out.exists():raise FileExistsError('Preserve prior intake')
    archive=source/'source.sql.gz';manifest=json.loads((source/'manifest.json').read_text(encoding='utf-8-sig'))
    with archive.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=manifest['sha256']:raise ValueError('Source hash mismatch')
    annotation_path=ROOT/'data/external/sappelli_enron_audit_v1/source.csv'
    with annotation_path.open(encoding='utf-8-sig',newline='') as f:annotations=list(csv.DictReader(f,delimiter=';'))
    counts=Counter(r['Id1'].strip() for r in annotations)
    selected={int(r['Id1']):r for r in annotations if counts[r['Id1']]==1 and r['REA1']==r['REA2']=='immediate reply'}
    if len(selected)!=112:raise ValueError('Annotation snapshot changed')
    matched={};active=False;message_rows=0;insert_blocks=0;columns=None
    with gzip.open(archive,'rt',encoding='utf-8',errors='strict') as f:
        for line in f:
            if line.startswith('INSERT INTO `message`'):
                if line.strip()!=EXPECTED_HEADER:raise ValueError('Unexpected message schema')
                active=True;insert_blocks+=1;continue
            if not active:continue
            values=parse_tuple(line)
            if len(values)!=7 or not isinstance(values[0],int):raise ValueError('Unexpected message row')
            message_rows+=1;mid=values[0]
            if mid in selected:
                if mid in matched:raise ValueError('Duplicate source message ID')
                _,sender,date,message_id,subject,body,folder=values
                if not isinstance(body,str) or not isinstance(subject,str):raise ValueError('Missing body/subject')
                matched[mid]=dict(id=f'sappelli_enron_mid_{mid}',source_mid=mid,source_type='public_real_candidate',
                    source='Maintainer Enron MySQL v5 with Sappelli2016 annotations',source_message_id=message_id,
                    source_folder=folder,source_date_raw=date,received_at=None,subject=subject,text=body,
                    source_tuple_sha256=hashlib.sha256(line.encode('utf-8')).hexdigest(),
                    body_sha256=hashlib.sha256(' '.join(body.casefold().split()).encode('utf-8')).hexdigest(),
                    selection='Both source annotators marked immediate reply; source ID occurs once in annotation CSV.',
                    label=None,annotation_status='unreviewed_under_actionsignal_policy',split='unassigned',
                    human_approved=False,training_eligible=False,generation_input_allowed=False,
                    public_release_approved=False,assistant_semantically_reviewed=False,
                    qa_flags=['privacy_review_required','source_family_overlap_check_pending','source_date_is_not_verified_receipt',
                        'source_annotation_taxonomy_differs','no_action_signal_human_label'])
            if line.rstrip().endswith(';'):active=False
    if active:raise ValueError('Incomplete SQL statement')
    out.mkdir(parents=True)
    rows=[matched[k] for k in sorted(matched)]
    raw=''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows).encode('utf-8')
    (out/'candidates.jsonl').write_bytes(raw)
    result=dict(stage='exact_source_mid_lookup_no_semantic_labeling',source_url=manifest['url'],
        sql_sha256=manifest['sha256'],annotation_sha256=hashlib.sha256(annotation_path.read_bytes()).hexdigest(),
        candidate_sha256=hashlib.sha256(raw).hexdigest(),runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        message_rows_scanned=message_rows,message_insert_blocks=insert_blocks,selected_annotation_ids=len(selected),
        matched_ids=len(matched),missing_ids=sorted(set(selected)-set(matched)),
        unique_normalized_bodies=len({r['body_sha256'] for r in rows}),
        body_length_min=min((len(r['text']) for r in rows),default=0),body_length_max=max((len(r['text']) for r in rows),default=0),
        accepted_urgency_labels=0,verified_receipt_timestamps=0,human_approved=0,
        limitations=['Exact IDs in the researcher-specified MySQL release; not a new independent Enron source.',
            'No semantic scope review, privacy approval or evaluation independence established.',
            'Immediate reply source annotations are retrieval hints, never automatic urgent labels.',
            'Naive source datetime strings cannot establish receipt time or timezone.',
            'Source identifiers and complete message text stay local; public output contains aggregates only.'])
    (out/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    (ROOT/'results/sappelli_message_matching.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
