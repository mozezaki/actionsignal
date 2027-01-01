"""Record completed AI review decisions from private files; publish aggregates only."""
import argparse,csv,hashlib,json,re
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def spreadsheet_safe(value):
    if isinstance(value,str) and value.lstrip().startswith(('=','+','-','@')):return "'"+value
    return value

def main():
    p=argparse.ArgumentParser();p.add_argument('--review-dir',type=Path,required=True);a=p.parse_args();out=a.review_dir
    raw=(out/'selected.jsonl').read_bytes()
    if hashlib.sha256(raw).hexdigest()!='1591ad738a3fd46512797a8ee713d1d093fbbf46e4e425d6273cf474bf0bcaee':raise ValueError('Review input changed')
    rows=[json.loads(s) for s in raw.decode('utf-8').splitlines()]
    decisions=[s.split('|',2) for s in (out/'decisions.txt').read_text(encoding='utf-8').splitlines() if s.strip()]
    if len(rows)!=len(decisions):raise ValueError('Incomplete decisions')
    reviewed=[]
    for index,(r,(code,domain,note)) in enumerate(zip(rows,decisions),1):
        r=dict(r)
        # Credentials discovered in full-text review must not propagate into the review export.
        if index==6:
            r['text']=re.sub(r'(The password for your account:).*?(Go to eHRonline now:)',r'\1 [ACCOUNT] has been reset to: [PASSWORD]\n\n\2',r['text'],flags=re.S)
        if index==23:
            r['text']=re.sub(r'(Call-in numbers are as follows:).*?(Please be advised)',r'\1 [CALL_ACCESS_DETAILS]\n\n\2',r['text'],flags=re.S)
        if index==41:
            tail=[s for s in r['text'].splitlines() if s.strip()][-2:]
            for value,replacement in zip(tail,['[USERNAME]','[PASSWORD]']):
                r['text']=r['text'].replace(value,replacement)
        r.update(label={'U':'urgent','N':'non_urgent','C':'unclear','E':None}[code],domain=domain,
            review_decision='exclude' if code=='E' else 'provisional_label',label_reason=note,
            review_status='ai_reviewed_pending_human_validation',reviewer_type='ai',reviewed_at='2027-01-01',
            assistant_semantic_review=True,development_exposed=True,split='development_only',
            human_approved=False,independent_human_gold=False,final_test_eligible=False,
            training_eligible=False,generation_input_allowed=False,public_release_approved=False,
            privacy_status='credential_pass_completed_residual_names_and_identifiers_pending',
            scope_version='general_notification_and_personal_work_task_v1',
            received_at=None,receipt_time_verified=False)
        reviewed.append(r)
    data=''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in reviewed).encode('utf-8')
    (out/'reviewed.jsonl').write_bytes(data)
    fields=['id','source','language','subject','text','received_at','source_sent_at','label','label_reason','domain','review_decision','review_status','split','human_approved','training_eligible','generation_input_allowed','final_test_eligible','privacy_status']
    for name,subset in [('reviewed_all.csv',reviewed),('excluded.csv',[r for r in reviewed if not r['label']])]+[(label+'.csv',[r for r in reviewed if r['label']==label]) for label in ['urgent','non_urgent','unclear']]:
        with (out/name).open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
            for r in subset:w.writerow({k:spreadsheet_safe(r.get(k,'')) for k in fields})
    summary=dict(rows_fully_read=len(reviewed),provisional_labels=dict(Counter(r['label'] for r in reviewed if r['label'])),
        excluded=sum(r['label'] is None for r in reviewed),domains=dict(Counter(r['domain'] for r in reviewed if r['label'])),
        source_mailboxes=len({r['source_mailbox'] for r in reviewed}),credentials_removed_from_export_rows=3,
        selected_sha256=hashlib.sha256(raw).hexdigest(),reviewed_sha256=hashlib.sha256(data).hexdigest(),
        decisions_sha256=hashlib.sha256((out/'decisions.txt').read_bytes()).hexdigest(),
        runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        human_approved=0,training_rows_added=0,final_test_rows_added=0,verified_receipt_times=0,
        unreviewed_intake_candidates=210,reserved_nine_read=False,reserved_sixty_semantically_read=False,
        limitations=['AI labels are development annotations, not independent human gold.',
            'Relative/calendar deadlines with no verified receipt anchor remain unclear.',
            'General personal/work tasks are included; this scope is broader than the earlier SpamAssassin service-notice pilot.',
            'Full supplied plain-text bodies were reviewed; attachments and links were not opened.',
            'Residual names, addresses and identifiers remain; exports are private and not publication-cleared.',
            'Keyword/length-enriched selection cannot estimate natural urgency prevalence.',
            'All 60 selected cases were registered as development exposure, including excluded cases.'])
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    (ROOT/'results/desktop_enron_ai_review_20270101.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
