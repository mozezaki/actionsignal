"""Check publisher-listed removals by path, without displaying message content.

Source: https://www.cs.cmu.edu/~enron/DELETIONS.txt (checked 2027-01-01).
Path agreement is not proof that a third-party CSV equals the latest CMU release.
"""
import argparse,csv,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
WITHDRAWN={'maildir/skilling-j/1584.'}
WITHDRAWN.update('maildir/gay-r/'+folder+'/'+number+'.' for folder,numbers in [('all_documents',['12','206','74']),('sent',['12','205','74'])] for number in numbers)
WITHDRAWN.update('maildir/richey-c/'+folder+'/'+number+'.' for folder,numbers in [('sent_items',['15','2','20','3','32','36','4','45','5','6','7']),('inbox',['10','11','13','14','15','16','17','2','33','34','44','45'])] for number in numbers)
def load(p):return [json.loads(s) for s in p.read_text(encoding='utf-8').splitlines() if s.strip()]
def main():
    p=argparse.ArgumentParser();p.add_argument('--csv',type=Path,required=True);p.add_argument('--pool',type=Path,required=True);a=p.parse_args()
    csv.field_size_limit(64*1024*1024);hits=[];total=0
    with a.csv.open(encoding='utf-8-sig',newline='') as f:
        for total,row in enumerate(csv.DictReader(f),1):
            path='maildir/'+row['file'].strip('/')
            if path in WITHDRAWN:hits.append(dict(source_csv_row=total,archive_member=path))
    sets={'new_pool':load(a.pool/'source_records.jsonl'),'desktop_shortlist':load(ROOT/'data/private/msg_datasets_intake_20270101/enron_selected_source.jsonl')}
    flagged={name:[dict(id=r['id'],archive_member=r['archive_member']) for r in rows if r.get('archive_member') in WITHDRAWN] for name,rows in sets.items()}
    (a.pool/'publisher_withdrawal_matches.json').write_text(json.dumps(flagged,indent=2)+'\n',encoding='utf-8')
    report=dict(publisher_deletion_list='https://www.cs.cmu.edu/~enron/DELETIONS.txt',checked_at='2027-01-01',listed_paths=len(WITHDRAWN),
        user_csv_rows=total,user_csv_listed_path_matches=len(hits),selected_matches={k:len(v) for k,v in flagged.items()},
        runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        release_equivalence_verified=False,redistribution_approved=False,
        limitations=['Path-only removal-list check does not detect copies under other paths or prove official release equivalence.',
            'The original download is preserved; any selected matches are deferred from the provisional export.',
            'CMU requests use of its May 2015 release and attention to participant privacy. No blanket redistribution license was inferred.'])
    (a.pool/'withdrawal_audit.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    (ROOT/'results/enron_publisher_withdrawal_check.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
