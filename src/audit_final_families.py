"""Suggest conservative family links without assigning labels or evaluation splits."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import unicodedata

ROOT=Path(__file__).resolve().parents[1]


def normalize(text,template=False):
    text=unicodedata.normalize('NFKC',text).casefold()
    if template:
        text=re.sub(r'\[[^\]]*\]',' [redacted] ',text)
        text=re.sub(r'https?://\S+',' [url] ',text)
        text=re.sub(r'\d+','#',text)
    return ' '.join(text.split())


def shingles(text):return {text[i:i+5] for i in range(max(0,len(text)-4))}


def flags(row):
    combined=(row.get('subject') or '')+'\n'+row['text'];found=[]
    if re.search(r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}',combined):found.append('email_address_pattern')
    if re.search(r'https?://\S+',combined):found.append('url_requires_privacy_check')
    if re.search(r'(?<!\d)\d{7,}(?!\d)',combined):found.append('long_digit_identifier_pattern')
    if '\ufffd' in combined or re.search(r'\?{3,}',combined):found.append('possible_encoding_damage')
    if re.search(r'one[- ]time (?:code|password)|verification code|קוד (?:אימות|חד פעמי)',combined,re.I):found.append('possible_verification_code_scope')
    try:
        if datetime.fromisoformat(row['received_at'].replace('Z','+00:00')).tzinfo is None:raise ValueError()
    except (KeyError,ValueError,AttributeError):found.append('missing_or_unzoned_receipt')
    return found


def audit(datasets):
    records=[]
    for dataset,rows in datasets.items():
        ids=[r['id'] for r in rows]
        if len(ids)!=len(set(ids)):raise ValueError('Duplicate IDs within source')
        for row in rows:
            if any(word in str(row.get('split','')).lower() for word in ['test','holdout']):
                raise ValueError('Reserved evaluation rows are outside this audit scope')
            records.append(dict(dataset=dataset,row=row))
    parent=list(range(len(records)))
    def find(i):
        while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
        return i
    def union(i,j):parent[find(j)]=find(i)
    cache=[]
    for item in records:
        row=item['row'];body=normalize(row['text'],True)
        cache.append(dict(raw=normalize(row['text']),body=body,subject=normalize(row.get('subject') or '',True),grams=shingles(body)))
    links=[]
    for i in range(len(records)):
        for j in range(i):
            a,b=cache[i],cache[j];reasons=[];score=None
            ri,rj=records[i],records[j]
            if a['raw'] and a['raw']==b['raw']:reasons.append('exact_normalized_body')
            elif len(a['body'])>=40 and a['body']==b['body']:reasons.append('same_body_after_variable_masking')
            if len(a['subject'])>=8 and a['subject']==b['subject']:reasons.append('same_normalized_subject')
            if len(a['grams'])>=30 and len(b['grams'])>=30:
                score=2*len(a['grams']&b['grams'])/(len(a['grams'])+len(b['grams']))
                if score>=.85:reasons.append('body_character_5gram_dice_at_least_085')
            if ri['dataset']==rj['dataset']=='historical_development' and ri['row'].get('template_group') and ri['row']['template_group']==rj['row'].get('template_group'):
                reasons.append('existing_development_family')
            if reasons:
                union(i,j);links.append(dict(left_index=j,right_index=i,reasons=reasons,dice=score))
    components=defaultdict(list)
    for i in range(len(records)):components[find(i)].append(i)
    groups=[];group_by_index={}
    for n,indices in enumerate(components.values(),1):
        group_id=f'provisional-family-{n:03d}'
        has_seen=any(records[i]['dataset']=='historical_development' for i in indices)
        members=[dict(dataset=records[i]['dataset'],id=records[i]['row']['id']) for i in indices]
        groups.append(dict(provisional_family=group_id,members=members,linked_to_seen_development=has_seen,
                           split_assignment=None,human_family_confirmed=False))
        for i in indices:group_by_index[i]=(group_id,has_seen)
    pending=[]
    for i,item in enumerate(records):
        if item['dataset']=='historical_development':continue
        group,seen=group_by_index[i]
        pending.append(dict(dataset=item['dataset'],id=item['row']['id'],provisional_family=group,
                            linked_to_seen_development=seen,screening_flags=flags(item['row']),
                            split='unassigned',training_eligible=False))
    private=dict(groups=groups,links=links,records=[dict(dataset=r['dataset'],id=r['row']['id']) for r in records],pending=pending)
    summary=dict(source_rows={k:len(v) for k,v in datasets.items()},pending_rows=len(pending),
        proposed_components=len(groups),pending_components=len({r['provisional_family'] for r in pending}),
        pending_rows_linked_to_seen_development=sum(r['linked_to_seen_development'] for r in pending),
        pending_rows_with_screening_flags=sum(bool(r['screening_flags']) for r in pending),
        flag_counts=dict(Counter(flag for row in pending for flag in row['screening_flags'])),
        pair_link_reason_counts=dict(Counter(reason for pair in links for reason in pair['reasons'])),
        assigned_to_test=0,human_family_confirmations=0,training_eligible=0,
        reserved_candidates_read=False,
        limitations=['Conservative automated suggestions; not semantic duplicate adjudication.',
            'Matching subjects or boilerplate can overgroup unrelated messages.',
            'Different wording/provider aliases can hide family overlap; an unlinked row is not proven independent.',
            'Privacy/scope patterns are flags, not confirmed violations or automatic exclusions.',
            'The nine reserved candidates are not read; cross-reserved overlap remains unaudited.'])
    summary['screening_by_source']={name:dict(
        rows=sum(r['dataset']==name for r in pending),
        rows_linked_to_seen_development=sum(r['dataset']==name and r['linked_to_seen_development'] for r in pending),
        rows_with_flags=sum(r['dataset']==name and bool(r['screening_flags']) for r in pending))
        for name in datasets if name!='historical_development'}
    return private,summary


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run',type=Path,required=True);a=p.parse_args()
    if a.run.exists():raise ValueError('Fresh audit directory required')
    paths={'reviewed_recent':ROOT/'data/private/final_review_round1.jsonl',
           'unreviewed_older':ROOT/'data/private/rare_mail_review_candidates_20261230.jsonl',
           'historical_development':ROOT/'data/private/development36_adjudicated_v1.jsonl'}
    datasets={k:[json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line.strip()] for k,path in paths.items()}
    private,summary=audit(datasets)
    summary['source_sha256']={k:hashlib.sha256(path.read_bytes()).hexdigest() for k,path in paths.items()}
    summary['runner_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    a.run.mkdir(parents=True)
    (a.run/'family_suggestions.json').write_text(json.dumps(private,indent=2),encoding='utf-8')
    (a.run/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
