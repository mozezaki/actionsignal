"""Build private human review from parsed email candidates; do not publish the page."""
import csv
import hashlib
import json
from pathlib import Path
from build_fresh_real_review import HTML

ROOT=Path(__file__).resolve().parents[1]


def build(rows, source_hash):
    page=HTML.replace('60 candidates. No suggested labels.',f'{len(rows)} candidates. AI labels are hidden; order prioritizes urgent suggestions and flagged cases.')
    page=page.replace('Fresh real review','Email candidate review').replace('Fresh real review','Email candidate review')
    page=page.replace('Receipt times are unavailable. Source dates are not verified receipt times.',
        'The displayed receipt time is a source claim, not independently verified. Only enter a verified time after checking the original mailbox metadata, and explain your evidence.')
    page=page.replace('<label>Decision<select',
        '<label>Verified receipt time (optional; ISO 8601 with timezone)<input id="receipt" placeholder="2026-01-01T12:00:00+02:00"></label><label>Receipt verification evidence<textarea id="receiptEvidence" rows="2" placeholder="How did you verify the received time? Leave blank if not verified."></textarea></label><label>Decision<select')
    page=page.replace('actionsignal-fresh-v1-', 'actionsignal-dot-email-v1-')
    page=page.replace('privacy:el(\'privacy\').checked}',"privacy:el('privacy').checked,receipt:el('receipt').value.trim(),receiptEvidence:el('receiptEvidence').value.trim()}")
    page=page.replace('Receipt: unknown','Claimed receipt: ${r.claimed_receipt} | ${r.review_flags}')
    page=page.replace("el('privacy').checked=!!a.privacy;", "el('privacy').checked=!!a.privacy;el('receipt').value=a.receipt||'';el('receiptEvidence').value=a.receiptEvidence||'';")
    page=page.replace("'privacy','reviewer']", "'privacy','reviewer','receipt','receiptEvidence']")
    guard="if(chosen.some(r=>{const a=answers[r.id];return a.receipt&&(!a.receiptEvidence||!/^\\d{4}-\\d{2}-\\d{2}T.*(?:Z|[+-]\\d{2}:\\d{2})$/.test(a.receipt)||Number.isNaN(Date.parse(a.receipt)))})){el('message').textContent='Verified receipt requires a valid timezone and evidence. Otherwise leave it blank.';return}"
    page=page.replace("const header=['id'",guard+"const header=['id'")
    page=page.replace("'reviewer','review_schema'];", "'reviewer','review_schema','receipt_evidence'];")
    page=page.replace("a.note,'',sourceHash", "a.note,a.receipt,sourceHash")
    page=page.replace("'fresh_public_v1'].map", "'dot_email_v1',a.receiptEvidence].map")
    page=page.replace('ActionSignal_Fresh_Real_Decisions.csv','ActionSignal_Email_Review_Decisions.csv')
    page=page.replace('__ROWS__',json.dumps(rows,ensure_ascii=False).replace('<','\\u003c')).replace('__HASH__',source_hash)
    return page


def main():
    folder=ROOT/'data/private/dot_email_intake_v1';source=folder/'library_text_snapshot.csv';raw=source.read_bytes()
    details={r['id']:r for r in json.loads((folder/'audit_details.json').read_text())}
    with source.open(encoding='utf-8-sig',newline='') as f: data=list(csv.DictReader(f))
    data.sort(key=lambda r:(r['suggested_label']!='urgent',not bool(details[r['id']]['possible_cross_source_matches'] or details[r['id']]['manual_scope_hold']),r['id']))
    rows=[]
    for r in data:
        d=details[r['id']];warnings=[]
        if d['possible_cross_source_matches']: warnings.append('Possible overlap with existing project data; do not assume independent')
        if d['manual_scope_hold']: warnings.append('Defer: cancellation policy unresolved')
        if d['source_family_size']>1:warnings.append('Repeated source family; needs group audit')
        rows.append(dict(id=r['id'],subject=r['subject'],text=r['text'],source_name='Private email',
                         claimed_receipt=r['received_at'],review_flags='; '.join(warnings) or 'No automated overlap flag; independence unverified'))
    out=folder/'ActionSignal_Email_Review.html'
    if out.exists():raise FileExistsError('Preserve earlier review page')
    out.write_text(build(rows,hashlib.sha256(raw).hexdigest()),encoding='utf-8')
    print(json.dumps(dict(rows=len(rows),suggested_labels_embedded=0,output=str(out))))


if __name__=='__main__':main()
