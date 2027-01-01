"""Prepare a private label-blind subset using the existing overlap-hold sidecar only."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
from build_fresh_real_review import HTML

ROOT=Path(__file__).resolve().parents[1]
PARENT=ROOT/'data/private/fresh_public_review_v1/candidates.jsonl'
HOLDS=ROOT/'data/private/real_scale_pool_v1/followup_002/reserved_group_holds/reserved_holds.jsonl'
HOLD_REPORT=ROOT/'results/reserved_group_hold_followup002.json'
PUBLIC=ROOT/'results/reserved_review_v2_preparation.json'


def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def select_unflagged(rows, holds):
    if len({r['id'] for r in rows})!=len(rows) or len({h['id'] for h in holds})!=len(holds):
        raise ValueError('Duplicate candidate or hold ID')
    if {r['id'] for r in rows}!={h['id'] for h in holds}:
        raise ValueError('Hold sidecar must cover the exact candidate snapshot')
    by_id={h['id']:h for h in holds};selected=[]
    for row in rows:
        if (row.get('label') is not None or row.get('annotation_status')!='awaiting_human_review'
            or any(row.get(k) is not False for k in ['training_eligible','generation_input_allowed',
                         'human_approved','public_release_approved','assistant_semantic_review','development_exposed'])):
            raise ValueError('Expected unseen, unlabeled and unapproved reserved candidates')
        hold=by_id[row['id']]
        if type(hold.get('independent_test_hold')) is not bool or hold.get('independent_test_approved') is not False:
            raise ValueError('Unverified hold metadata')
        if not hold['independent_test_hold']:
            selected.append(dict(row,independent_test_hold=False,independent_test_approved=False,
                                 reserved_review_bundle='unflagged_reserved_v2'))
    if not selected:raise ValueError('No unflagged review candidates')
    return selected


def render_page(rows, source_hash, parent_hash):
    # Only these fields enter the page. No retrieval keywords, groups, source dates or model labels.
    payload=[dict(id=r['id'],subject=r['subject'],text=r['text'],
                  source_name='NUS SMS' if r['id'].startswith('nus_') else 'Enron email') for r in rows]
    page=HTML.replace('60 candidates.',f'{len(rows)} reserved candidates. One overlap-held candidate is omitted; the originals are preserved.')
    page=page.replace('Fresh real review','Reserved review - 59 candidates')
    page=page.replace("'ActionSignal_Fresh_Real_Decisions.csv'","'ActionSignal_Reserved_Review_Decisions.csv'")
    page=page.replace("answers=saved.answers||{};el('reviewer').value=saved.reviewer||''",
        "const legacy=Object.keys(saved).length?saved:JSON.parse(localStorage.getItem('actionsignal-fresh-v1-__PARENT_HASH__')||'{}');"
        "const allowed=new Set(rows.map(r=>r.id));answers=Object.fromEntries(Object.entries(legacy.answers||{}).filter(([id])=>allowed.has(id)));"
        "el('reviewer').value=legacy.reviewer||''")
    page=page.replace('This page makes no network requests.',
        'This page makes no network requests. No model suggestions are shown. These are review candidates, not an approved test set.')
    page=page.replace('__ROWS__',json.dumps(payload,ensure_ascii=False).replace('<','\\u003c'))
    return page.replace('__HASH__',source_hash).replace('__PARENT_HASH__',parent_hash)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--out',type=Path,required=True);args=parser.parse_args()
    if args.out.exists() or PUBLIC.exists():raise FileExistsError('Preserve completed review bundles')
    hold_report=json.loads(HOLD_REPORT.read_text(encoding='utf-8'))
    audit=json.loads((ROOT/'results/real_working_group_audit_followup002.json').read_text(encoding='utf-8'))
    assert digest(PARENT)==audit['reserved_candidate_sha256']
    assert digest(HOLDS)==hold_report['sidecar_sha256']
    rows=[json.loads(s) for s in PARENT.read_text(encoding='utf-8').splitlines()]
    holds=[json.loads(s) for s in HOLDS.read_text(encoding='utf-8').splitlines()]
    selected=select_unflagged(rows,holds)
    assert (len(rows),len(selected))==(60,59)
    args.out.mkdir(parents=True)
    source=args.out/'candidates.jsonl'
    source.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in selected),encoding='utf-8')
    html=args.out/'ActionSignal_Reserved_Review_59.html'
    html.write_text(render_page(selected,digest(source),digest(PARENT)),encoding='utf-8')
    report=dict(stage='unflagged_reserved_human_review_preparation',parent_rows=60,held_rows_omitted=1,review_rows=59,
        sources=dict(Counter('NUS' if r['id'].startswith('nus_') else 'Enron' for r in selected)),
        labels_embedded=0,labels_assigned=0,training_rows_added=0,final_test_rows_added=0,
        reserved_bodies_semantically_read=False,private_nine_read=False,original_inputs_modified=False,
        parent_sha256=digest(PARENT),hold_sidecar_sha256=digest(HOLDS),hold_report_sha256=digest(HOLD_REPORT),
        review_source_sha256=digest(source),review_html_sha256=digest(html),runner_sha256=digest(Path(__file__)),
        ui_template_sha256=digest(ROOT/'src/build_fresh_real_review.py'),
        limitations=['Unflagged does not certify source/template independence or human-gold labels.',
                     'Receipt timestamps remain unknown; do not invent dates to complete labels.',
                     'Automatic redaction is incomplete; the reviewer must check privacy and context.',
                     'No real bodies were displayed to the assistant or passed to a model.',
                     'Browser autosave migration works only if the old storage is available on the same origin.',
                     'These are 59 existing reserved messages, not 59 additions to the real inventory.'])
    assert digest(PARENT)==audit['reserved_candidate_sha256'] and digest(HOLDS)==hold_report['sidecar_sha256']
    for path in [args.out/'summary.json',PUBLIC]:path.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
