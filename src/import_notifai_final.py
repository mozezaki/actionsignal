"""Download a pinned, licensed synthetic source into a review-only quarantine."""
import argparse,hashlib,json,re,urllib.request
from collections import Counter
from pathlib import Path
REPO='charlesfeng1/notifai-dataset'
ROOT=Path(__file__).resolve().parents[1]
def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'ActionSignal-research/1.0'}),timeout=60) as r:return r.read()
def normalize(row,index,revision):
    n=row.get('notification') or {};text=n.get('body') or '';subject=n.get('title') or ''
    if not isinstance(text,str) or not text.strip():return None
    joined=subject+' '+text
    if re.search(r'[\u3400-\u9fff]',joined):return None
    if not re.search('[A-Za-z]',joined):return None
    flags=[]
    if re.search(r'\b(otp|verification code|one.time (?:code|password)|scam|phishing)\b',joined,re.I):flags.append('scope_review_required')
    return dict(id=f'notifai_public_{index:05d}',source_id=str(row.get('id','')),text=text.strip(),subject=subject,
        received_at=None,language='en_candidate',source_type='public_synthetic',source=REPO,source_revision=revision,
        original_classification=row.get('classification'),label=None,annotation_status='unreviewed',training_eligible=False,
        template_group=None,qa_flags=flags+['missing_receipt_time','language_and_policy_review_required'])
def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,default=ROOT/'data/external/notifai_final_v1');a=p.parse_args()
    if a.out.exists():raise FileExistsError('Choose a fresh output directory; preserve snapshots')
    meta=json.loads(fetch('https://huggingface.co/api/datasets/'+REPO));rev=meta['sha']
    base='https://huggingface.co/datasets/'+REPO+'/resolve/'+rev+'/'
    card=fetch(base+'README.md');raw=fetch(base+'training_data.jsonl')
    assert 'Apache 2.0' in card.decode('utf-8'),'License needs manual verification'
    a.out.mkdir(parents=True);(a.out/'README_source.md').write_bytes(card);(a.out/'training_data_source.jsonl').write_bytes(raw)
    parsed=[];bad=[]
    for i,line in enumerate(raw.decode('utf-8-sig').splitlines(),1):
        if not line.strip():continue
        try:parsed.append((i,json.loads(line)))
        except json.JSONDecodeError:bad.append(i)
    candidates=[];seen=set();duplicates=0
    for i,row in parsed:
        r=normalize(row,i,rev)
        if r is None:continue
        key=' '.join((r['subject']+' '+r['text']).lower().split())
        if key in seen:duplicates+=1;continue
        seen.add(key);candidates.append(r)
    (a.out/'candidates.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in candidates),encoding='utf-8')
    summary=dict(source=REPO,revision=rev,declared_license='Apache-2.0',origin='synthetic per source card',
        raw_sha256=hashlib.sha256(raw).hexdigest(),raw_bytes=len(raw),parsed_rows=len(parsed),malformed_lines=bad,
        english_heuristic_unique_candidates=len(candidates),duplicate_english_candidates_removed=duplicates,
        source_folder_counts=dict(Counter((r['original_classification'] or {}).get('folder','missing') for r in candidates)),
        approved_urgency_labels=0,training_eligible=0,status='quarantine_pending_language_scope_label_and_family_review',
        limitations=['Source card says16000 and viewer10800; report downloaded counts separately.','English script filter is not language verification.','Source priority is not our urgency gold label.','No receipt time invented.','This corpus cannot substitute for real evaluation.'])
    (a.out/'intake_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
