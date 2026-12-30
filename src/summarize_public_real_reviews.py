"""Summarize explicitly AI-reviewed real candidates without exposing their text."""
import argparse
import collections
import hashlib
import json
from pathlib import Path

def summarize(paths):
    all_rows=[];inputs=[]
    for path in paths:
        raw=path.read_bytes();rows=[json.loads(line) for line in raw.decode('utf-8').splitlines() if line.strip()]
        inputs.append({'sha256':hashlib.sha256(raw).hexdigest(),'rows':len(rows)})
        all_rows.extend(rows)
    ids=[r['id'] for r in all_rows]
    if len(set(ids))!=len(ids):raise ValueError('Duplicate review IDs across files')
    for r in all_rows:
        if r.get('reviewer_type')!='ai' or not r.get('development_exposed'):raise ValueError('Explicit AI attribution and development exposure required')
        for flag in ('human_approved','independent_human_gold','public_release_approved','training_eligible','generation_input_allowed'):
            if r.get(flag) is not False:raise ValueError('This progress report accepts unapproved AI real reviews only: '+flag)
        if r['review_decision']=='provisional_label':
            if r.get('label') not in {'urgent','non_urgent','unclear'}:raise ValueError('Missing provisional label')
        elif r['review_decision'] in {'hold','exclude'}:
            if r.get('label') is not None:raise ValueError('Held/excluded row has a label')
        else:raise ValueError('Unknown decision')
    sources=collections.defaultdict(list)
    for r in all_rows:sources[r['source']].append(r)
    counts=lambda rows:dict(collections.Counter(r['label'] for r in rows if r['label']))
    return dict(reviewed_rows=len(all_rows),provisional_labels=sum(r['label'] is not None for r in all_rows),
        labels=counts(all_rows),decisions=dict(collections.Counter(r['review_decision'] for r in all_rows)),
        by_source={source:{'reviewed_rows':len(rows),'labels':counts(rows),
            'decisions':dict(collections.Counter(r['review_decision'] for r in rows))} for source,rows in sources.items()},
        human_approved=0,independent_human_gold=0,public_release_approved=0,training_eligible=0,
        input_files=inputs,runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        limitations=['Provisional AI judgments are not human gold or independent inter-annotator agreement.',
            'Enriched/adaptive samples do not estimate natural urgency prevalence.',
            'Source/template grouping and privacy review remain incomplete.',
            'All reviewed examples are development-exposed and excluded from generation.',
            'Public corpora may be in model pretraining; receipt times are unverified.',
            'Keep sentence-level intent resources separate from message-level review counts.'])

def main():
    p=argparse.ArgumentParser();p.add_argument('--reviews',nargs='+',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    result=summarize(a.reviews);a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,indent=2))

if __name__=='__main__':main()
