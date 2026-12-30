"""Apply explicit AI scope decisions to the pinned thirteen-message development sample."""
import hashlib
import json
from pathlib import Path
from audit_enron_real import normalized_key
from summarize_public_real_reviews import summarize

ROOT=Path(__file__).resolve().parents[1]
EXPECTED='f009cc55f020839c99621a37011690d701e28db42bdfc2c78c99e11c1de402f8'
DECISIONS={
 181163:('hold',None,'Long brokerage thread contains multiple proposed and requested actions; current recipient obligation and thread scope need adjudication.'),
 143541:('hold',None,'Current reply explicitly reports incomplete quoted content, and the forwarded material ends mid-sentence. Do not repair the missing context or infer urgency from now alone.'),
 142714:('provisional_label','unclear','School-photo logistics questions require a reply, but tomorrow lacks verified receipt context. Family-health details require private handling, not clinical interpretation.'),
 77681:('provisional_label','unclear','Current message asks for a status update without a current deadline. Quoted event dates do not establish its action window.'),
 33857:('provisional_label','non_urgent','Current top-level reply supplies the requested time information. The earlier invoice query is quoted context, not a new action request.'),
 1973:('provisional_label','unclear','Current reply requests an explanation of model assumptions, without a deadline or explicit immediate requirement.'),
 182198:('provisional_label','non_urgent','Optional free-ticket offer; response is conditional on interest. Event date does not make participation mandatory.'),
 33713:('provisional_label','non_urgent','Voluntary social meal planning and proposed days, with no required obligation.'),
 249802:('provisional_label','unclear','Requests interview scheduling details; no action deadline or verified receipt time.'),
 78240:('provisional_label','non_urgent','Optional social activity proposal. Mention of a canceled personal plan is context, not an appointment notice requiring recipient action.'),
 249055:('provisional_label','unclear','Requests thoughts on a proposed agreement; action timing is unspecified.'),
 1509:('provisional_label','unclear','Current message asks about the ability to receive a file format. The forwarded request does not provide a verified current deadline.'),
 173337:('hold',None,'Multi-party nested thread combines a current meeting request with older instructions. Soon is vague, and quoted immediately must not be promoted to a current action deadline.')}


def main():
    folder=ROOT/'data/external/sappelli_enron_audit_v1/scope_sample_v1'
    output=folder/'reviewed.jsonl'
    if output.exists():raise FileExistsError('Preserve original review')
    raw=(folder/'candidates.jsonl').read_bytes()
    if hashlib.sha256(raw).hexdigest()!=EXPECTED:raise ValueError('Decisions apply only to pinned sample')
    rows=[json.loads(s) for s in raw.decode('utf-8').splitlines()]
    if {r['source_mid'] for r in rows}!=set(DECISIONS):raise ValueError('Unexpected review IDs')
    for row in rows:
        decision,label,note=DECISIONS[row['source_mid']]
        row.update(review_decision=decision,label=label,review_note=note,reviewer_type='ai',reviewer='ChatGPT assistant',
            development_exposed=True,assistant_semantic_review=True,annotation_status='provisional_ai_review',
            human_approved=False,independent_human_gold=False,training_eligible=False,generation_input_allowed=False,
            public_release_approved=False,split='development_exposed_unassigned',review_source_sha256=EXPECTED,
            reviewed_at='2026-12-30',blind_review=False)
    output.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),encoding='utf-8')
    source=[json.loads(s) for s in (ROOT/'data/external/sappelli_enron_audit_v1/matched_v1/candidates.jsonl').read_text(encoding='utf-8').splitlines()]
    originals={r['id']:r for r in source}
    ledger=[dict(id=r['id'],source_message_id=originals[r['id']]['source_message_id'],
        body_sha256=normalized_key(originals[r['id']]['text']),development_exposed=True,
        generation_input_allowed=False,reason='assistant_semantic_scope_review') for r in rows]
    ledgerpath=ROOT/'data/external/sappelli_enron_audit_v1/development_exposure.jsonl'
    if ledgerpath.exists():raise FileExistsError('Merge existing exposure deliberately')
    ledgerpath.write_text(''.join(json.dumps(r)+'\n' for r in ledger))
    result=summarize([output])
    result.update(review_source_sha256=EXPECTED,review_runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  source_immediate_reply_count=len(rows),source_labels_transferred=False,
                  exposure_ledger_sha256=hashlib.sha256(ledgerpath.read_bytes()).hexdigest(),
                  separate_from_existing_public180=True)
    result['limitations']+=['Seven unverified owner-name groups; sample selected for source-label concordance and overlap avoidance.',
        'All thirteen source immediate-reply annotations were known, so review was not blind.',
        'Residual names, internal addresses and fused telephone numbers remain; text is not cleared for publication.',
        'Counts are a separate old-release development review; do not imply independent new Enron examples.']
    (ROOT/'results/sappelli_scope_review.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
