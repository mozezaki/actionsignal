"""Record explicit assistant scope decisions; no human approval or final-test claim."""
import hashlib
import json
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
# E excludes non-notification article/discussion content; C/N are provisional service-notice labels.
DECISIONS='''
E|Forwarded satirical article, not a recipient service notice or personal action request.
E|Public-policy discussion, not an actionable recipient notification.
E|Technical mailing-list inquiry addressed to an unspecified/named third party; outside the service-notice pilot scope.
E|Commentary about broadcasting rules, not a recipient notification.
C|Service endpoint retires tonight, but action applies only to an unknown recipient configuration.
E|Newsletter with optional public events, outside the service-notice pilot scope.
C|Delivery failure reported; importance of retrying and the required response time are not established.
E|Forwarded news article, not a recipient notification.
N|Announcement that security advisories will be emailed; no recipient remediation requested.
E|Technical discussion of user-interface behavior, not a service notification.
E|Open mailing-list troubleshooting question; not a direct recipient service request. Disclaimer urgency is irrelevant.
E|General discussion and hypothetical examples, not a recipient notification.
E|Article about a film website and quoted license terms; no recipient task.
N|Delivery retry warning explicitly says the recipient does not need to resend.
E|Reported conference networking issue in an article; no established recipient configuration or direct notice.
E|Entertainment newsletter and offers; outside this service-notice pilot scope.
E|Open mailing-list troubleshooting request, outside the service-notice pilot scope.
E|Forwarded third-party policy announcement/article; not a direct subscriber service notice in this representation.
N|Renewal is explicitly optional if the recipient wishes to retain the domain.
E|Forwarded joke and quoted conversation, outside the notification scope.
E|Technical mailing-list exchange and follow-up question, outside this service-notice pilot scope.
E|Software opinion/recommendation and signature, outside the notification scope.
E|Technical build instructions in a mailing-list reply, outside this service-notice pilot scope.
C|Service asks recipient to change an email format preference; completion deadline is absent.
E|Opinion about a product, not a recipient notification.
E|Technical mailing-list discussion and signature, outside the notification scope.
E|Technical implementation advice in a quoted thread, outside this service-notice pilot scope.
E|Speculative technical discussion, not a recipient notification.
E|General mailing-list feature question, not a direct recipient service notice.
E|Technical upgrade advice, outside this service-notice pilot scope.
'''

def main():
    out=ROOT/'data/private/spamassassin_pilot_v1'
    raw=(out/'selected.jsonl').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='8c54bcda6213d377896dac782499b869a4af0939f5354a24990d19553f128bbe'
    rows=[json.loads(s) for s in raw.decode('utf-8').splitlines()]
    decisions=[s.split('|',1) for s in DECISIONS.strip().splitlines()]
    assert len(rows)==len(decisions)==30
    output=[]
    for row,(code,note) in zip(rows,decisions):
        r=dict(row)
        r.update(label={'E':None,'C':'unclear','N':'non_urgent'}[code],
            review_decision='exclude' if code=='E' else 'provisional_label',review_note=note,
            reviewer='ChatGPT assistant',reviewer_type='ai',reviewed_at='2027-01-01',
            annotation_status='ai_scope_excluded' if code=='E' else 'provisional_ai_label',
            scope_version='spamassassin_service_notice_pilot_v1',scope_is_narrower_than_general_email_triage=True,
            assistant_semantic_review=True,development_exposed=True,human_approved=False,
            independent_human_gold=False,training_eligible=False,generation_input_allowed=False,
            final_test_eligible=False,public_release_approved=False,
            privacy_status='residual_identifiers_present_not_cleared',split='development_only')
        output.append(r)
    (out/'reviewed.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in output),encoding='utf-8')
    ledger=[dict(id=r['id'],body_sha256=hashlib.sha256(' '.join(r['text'].casefold().split()).encode()).hexdigest(),
        source_raw_sha256=r['source_raw_sha256'],source_message_id_sha256=r['source_message_id_sha256'],
        source_sender_hash=r['source_sender_hash'],source_family=r['source_family'],
        development_exposed=True,reviewed_at='2027-01-01',reason='Entire supplied redacted plain-text representation read for AI scope/urgency review') for r in output]
    (ROOT/'data/external/spamassassin_real_audit_v1/development_exposure.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in ledger))
    report=dict(rows_read=30,scope_excluded=sum(r['review_decision']=='exclude' for r in output),
        provisional_labels=dict(Counter(r['label'] for r in output if r['label'])),urgent_rows=0,
        human_approved=0,final_test_approved=0,training_rows_added=0,
        selection_sha256=hashlib.sha256(raw).hexdigest(),reviewed_sha256=hashlib.sha256((out/'reviewed.jsonl').read_bytes()).hexdigest(),
        scope='Narrow service-notice fit pilot; exclusions are not claims that technical or promotional emails have no urgency label.',
        conclusion='Low yield for service notices and no urgent example in this selected pilot; do not bulk-add the corpus to meet a size target.',
        limitations=['Small keyword/length-enriched sample; not a corpus prevalence estimate.',
          'Three non-urgent and three unclear labels are AI annotations with unverified receipt times.',
          'Automatic redaction leaves names, addresses, domains and signatures; no publication approval.',
          'Existing reserved60 and private9 were not displayed or semantically reviewed.'])
    (ROOT/'results/spamassassin_pilot_review.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
