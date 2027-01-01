"""Record the completed 206-case assistant review; export private rows and safe totals."""
import argparse,csv,hashlib,json,re
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
EXPECTED='d0c088077aee646b4cf228a4c2d841106a32bc9c39633af076558e7f1d337826'

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def load_decisions(folder):
    decisions=[];expected=1
    for path in sorted(folder.glob('decisions_*_*.txt')):
        match=re.fullmatch(r'decisions_(\d+)_(\d+)\.txt',path.name)
        if not match:raise ValueError('Invalid decision filename')
        start,end=map(int,match.groups())
        lines=[s.split('|',2) for s in path.read_text(encoding='utf-8').splitlines() if s.strip()]
        if start!=expected or len(lines)!=end-start+1:raise ValueError('Decision coverage gap or overlap')
        if any(len(s)!=3 or s[0] not in 'UNC EH'.replace(' ','') or not s[2] for s in lines):raise ValueError('Invalid decision')
        decisions.extend(lines);expected=end+1
    return decisions

def main():
    p=argparse.ArgumentParser();p.add_argument('--review-dir',type=Path,required=True);a=p.parse_args();out=a.review_dir
    source=out/'selected.jsonl'
    if digest(source)!=EXPECTED:raise ValueError('Input changed')
    rows=[json.loads(s) for s in source.read_text(encoding='utf-8').splitlines()]
    decisions=load_decisions(out)
    if len(rows)!=206 or len(rows)!=len(decisions):raise ValueError('Incomplete review')
    reviewed=[]
    for index,(row,(code,domain,note)) in enumerate(zip(rows,decisions),1):
        row=dict(row)
        # Keep original evidence private; these additional masks are not a full privacy clearance.
        if index==46:
            row['text']=re.sub(r'(?im)^.*(?:password|user\s*name|login).*$','[LOGIN_DETAILS_REDACTED]',row['text'])
        row['text']=re.sub(r'(?im)^.*(?:account\s*(?:number|no\.?|#)|routing\s*(?:number|no\.?|#)).*$','[ACCOUNT_DETAILS_REDACTED]',row['text'])
        row.update(label={'U':'urgent','N':'non_urgent','C':'unclear','E':None,'H':None}[code],domain=domain,
            review_decision={'E':'exclude','H':'policy_hold'}.get(code,'provisional_label'),label_reason=note,
            review_status='assistant_reviewed_development_only',annotation_status='assistant_reviewed',
            reviewer_type='ai',reviewed_at='2027-01-01',assistant_semantic_review=True,
            development_exposed=True,split='development_only',human_approved=False,
            independent_human_gold=False,final_test_eligible=False,training_eligible=False,
            generation_input_allowed=False,public_release_approved=False,
            privacy_status='private_residual_identifiers_pending',received_at=None,receipt_time_verified=False)
        reviewed.append(row)
    dest=out/'reviewed.jsonl';dest.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in reviewed),encoding='utf-8')
    fields=['id','source','subject','text','label','domain','label_reason','review_decision','review_status','split','human_approved','training_eligible','generation_input_allowed','final_test_eligible','privacy_status']
    for name,subset in [('reviewed_all',reviewed),('excluded',[r for r in reviewed if r['review_decision']=='exclude']),('policy_hold',[r for r in reviewed if r['review_decision']=='policy_hold'])]+[(label,[r for r in reviewed if r['label']==label]) for label in ['urgent','non_urgent','unclear']]:
        with (out/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader()
            for row in subset:
                values={k:row.get(k,'') for k in fields}
                values={k:("'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) else v) for k,v in values.items()}
                writer.writerow(values)
    earlier=json.loads((out.parent/'semantic_review/summary.json').read_text(encoding='utf-8'))
    counts=Counter(r['label'] for r in reviewed if r['label'])
    combined=counts+Counter(earlier['provisional_labels'])
    summary=dict(additional_fully_read=206,additional_labels=dict(counts),
        additional_exclusions=sum(r['review_decision']=='exclude' for r in reviewed),
        additional_policy_holds=sum(r['review_decision']=='policy_hold' for r in reviewed),
        shortlist_rows=270,total_fully_read=266,family_screen_exclusions_not_semantically_reviewed=4,
        total_provisional_labels=dict(combined),total_provisional_label_rows=sum(combined.values()),
        total_semantic_exclusions=earlier['excluded']+sum(r['review_decision']=='exclude' for r in reviewed),
        remaining_unreviewed_shortlist=0,selected_sha256=digest(source),reviewed_sha256=digest(dest),
        decisions_file_sha256={p.name:digest(p) for p in sorted(out.glob('decisions_*_*.txt'))},
        runner_sha256=digest(Path(__file__)),human_approved=0,training_rows_added=0,final_test_rows_added=0,
        reserved_nine_read=False,reserved_sixty_semantically_read=False,
        limitations=['Assistant AI annotations, not independent human gold.',
            'Full supplied bodies reviewed; no links or attachments opened.',
            'Unverified receipt times prevent calendar deadlines establishing 48-hour urgency.',
            'Private exports retain residual identifiers and cannot be redistributed.',
            'Keyword-enriched historical corporate email is not representative of modern phone notifications.'])
    for path in [out/'summary.json',ROOT/'results/desktop_enron_completed_review_20270101.json']:
        path.write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
