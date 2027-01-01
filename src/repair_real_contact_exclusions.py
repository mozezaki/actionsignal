"""Create private redaction candidates from explicitly selected repairable exclusions."""
import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
PLANS={
    'review_001': [25,26,34,35,46,53],
    'review_002': [1,8,12,15,31,34,35,64,65,83,96,98,103,117,131],
}
EXPECTED={
    'review_001':'d1464f7822c99776c3b49bb6803f39d347208806bb751fb50653a112ac17c8ec',
    'review_002':'67f40e17dc48bcbaf72e99a0b41b8baf90f0ccd6a06bb282e7943999362e7dd8',
}


def redact_contact(text):
    counts=Counter()
    # Learn credential tokens only from credential-labeled lines, then mask repeats.
    tokens=set()
    for line in text.splitlines():
        if re.search(r'(?i)(?:your\s+)?(?:one-time security key|password|user id|host code|participant code)',line):
            match=re.search(r'(?i)(?:\bis\b|will be\s*:|:)\s*([A-Za-z0-9!#@]{4,})\s*$',line)
            if match and match.group(1).lower() not in {'valid','below','only','immediately'}:
                tokens.add(match.group(1))
    for token in tokens:
        text,n=re.subn(r'(?<![A-Za-z0-9])'+re.escape(token)+r'(?![A-Za-z0-9])','[CREDENTIAL]',text)
        counts['credential']+=n
    patterns=[
        ('phone',r'(?<!\w)(?:\+?\d{1,3}[ .-]+)?(?:\(0\)[ .-]*)?\(?\d{2,3}\)?[ .-]+\d{3,4}[ .-]+\d{3,6}(?!\w)'),
        ('tracking',r'(?i)(?<=tracking number is )[A-Za-z0-9-]+'),
        ('order',r'(?i)(?<=order #)[A-Za-z0-9-]+'),
        ('account',r'(?i)(?<=account number )[A-Za-z0-9-]+'),
        ('account',r'(?i)(?<=foundation number )[A-Za-z0-9-]+'),
        ('account',r'(?i)(?<=foundation account: )[A-Za-z0-9-]+'),
        ('membership',r'\([A-Z]{2,6}-\d{3,8}\)'),
        ('address',r'(?im)^\s*Mail:\s*\d+[^\r\n]*'),
        ('address',r'(?im)^\s*\d+\s+(?:SW|SE|NW|NE)\s+[A-Za-z]+\s*,[^\r\n]*'),
        ('address',r'(?im)^\s*(?:\d{1,6}|One|Two|Three)\s+[^\r\n]{0,65}\b(?:Street|St\.?|Avenue|Ave\.?|Square|Lane|Drive|Boulevard|Blvd\.?|Place|Broadway|Westheimer)\b[^\r\n]*'),
        ('address',r'(?i)\b\d{2,6}\s+(?:N\.\s*)?\d{1,3}(?:st|nd|rd|th)\.?\s*(?:Street|St\.?)\s*,\s*[^\r\n,]{2,30},\s*[A-Z]{2}\s+\d{5}(?:-\d{4})?'),
        ('postal',r'(?im)^\s*[A-Za-z .?-]{2,35},\s*[A-Z]{2}\s+\d{5}(?:-\d{4})?\s*$'),
        ('postal',r'(?im)^\s*[A-Za-z .?-]{2,35},\s*(?:Texas|Georgia)\s+\d{5}(?:-\d{4})?\s*(?:USA)?\s*$'),
        ('postal',r'(?im)^\s*[A-Za-z .?-]{2,35},\s*[A-Z]{2}\s+[A-Z]\d[A-Z]\s*\d[A-Z]\d\s*$'),
        ('address',r'(?im)^\s*(?:Suite\s+\d+|Three Allen Center\s+\d+|\d+\s+Manulife Place)[^\r\n]*'),
    ]
    for kind,pattern in patterns:
        text,n=re.subn(pattern,'['+kind.upper()+']',text)
        counts[kind]+=n
    return text,{k:v for k,v in counts.items() if v}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    if args.out.exists():raise FileExistsError('Preserve redaction candidate runs')
    rows=[]
    for batch,numbers in PLANS.items():
        path=ROOT/'data/private/immediate_action_expansion_v1'/batch/'reviewed.jsonl'
        raw=path.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=EXPECTED[batch]:raise ValueError('Review source changed')
        source=[json.loads(s) for s in raw.decode('utf-8').splitlines()]
        for number in numbers:
            original=source[number-1]
            if original['decision']!='exclude' or original['domain']!='privacy':raise ValueError('Not a privacy exclusion')
            row=dict(original)
            row['text'],counts=redact_contact(row['text'])
            if not counts:raise ValueError('No repair performed')
            row.update(original_review_batch=batch,original_review_number=number,
                       previous_decision='exclude',previous_reason=original['reason'],
                       original_text_sha256=hashlib.sha256(original['text'].encode()).hexdigest(),
                       repair_redactions=counts,label=None,decision='pending',reason='',
                       assistant_semantic_review=False,label_origin='pending_repair_review',
                       review_status='redaction_repair_pending_assistant_review',
                       annotation_status='redaction_repair_pending_assistant_review',
                       privacy_status='targeted_redaction_not_complete_privacy_clearance',
                       training_eligible=False,final_test_eligible=False,public_release_approved=False,
                       human_approved=False,generation_input_allowed=False)
            rows.append(row)
    args.out.mkdir(parents=True)
    target=args.out/'candidates.jsonl'
    target.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),encoding='utf-8')
    summary=dict(rows=len(rows),sources=EXPECTED,plan=PLANS,
                 candidate_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
                 runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                 labels_assigned=0,training_rows_added=0,final_test_rows_added=0,
                 limitations=['Redaction candidates only; complete transformed text still requires review.',
                              'Source copies and prior exclusions remain unchanged. No dates or deadlines are invented.',
                              'Names and residual identifiers may remain; no publication or training approval.'])
    (args.out/'selection.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
