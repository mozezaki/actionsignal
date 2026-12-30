"""Create a local review copy with conservative identifier redaction, never approval."""
import argparse
import collections
import hashlib
import json
import re
from pathlib import Path

PATTERNS=[
    ('email',re.compile(r'\b[A-Z0-9._%+\-]+@[A-Z0-9.\-]+\.[A-Z]{2,}\b',re.I)),
    ('url',re.compile(r'https?://[^\s<>]+',re.I)),
    ('phone',re.compile(r'(?<!\d)(?:\(\d{3}\)\s*\d{3}[-. ]\d{4}|\d{3}[-./]\d{3}[-. ]\d{4})(?!\d)')),
    ('booking',re.compile(r'(?<=BOOKING REF )[A-Z0-9]{5,12}\b',re.I)),
    ('booking',re.compile(r'(?<=RESERVATION NUMBER\(S\)  )[A-Z0-9/]+\b',re.I)),
    ('booking',re.compile(r'(?<=CONFIRMATION: )[A-Z0-9]{5,16}\b',re.I)),
    ('loyalty',re.compile(r'(?<=FREQUENT FLYER )[A-Z0-9]{6,20}\b',re.I)),
    ('ticket',re.compile(r'(?<!\d)\d{3}[- ]\d{10}(?!\d)')),
    ('access_code',re.compile(r'(?<=passcode is )[A-Z0-9#]{4,20}',re.I)),
    ('account',re.compile(r"(?<=Acc't # )\d{7,20}\b",re.I)),
]

def redact(text):
    spans=[]
    for kind,pattern in PATTERNS:
        for match in pattern.finditer(text):spans.append((match.start(),match.end(),kind))
    # Prefer the widest match at an identical start; discard overlapping subordinate matches.
    selected=[];end=-1
    for start,stop,kind in sorted(spans,key=lambda x:(x[0],-x[1])):
        if start>=end:selected.append((start,stop,kind));end=stop
    clean=text
    for start,stop,kind in reversed(selected):clean=clean[:start]+'['+kind.upper()+']'+clean[stop:]
    return clean,collections.Counter(kind for start,stop,kind in selected)

def prepare(row):
    revised=dict(row);counts=collections.Counter()
    for field in ('subject','text'):
        revised[field],found=redact(row.get(field,'') or '');counts.update(found)
    revised.update(privacy_status='automated_redaction_pending_manual_review',
        human_approved=False,training_eligible=False,generation_input_allowed=False,
        public_release_approved=False,redaction_counts=dict(counts))
    revised['qa_flags']=sorted(set(row.get('qa_flags',[])+['names_addresses_and_identifiers_need_manual_review','redaction_context_preservation_needs_review']))
    return revised,counts

def main():
    p=argparse.ArgumentParser();p.add_argument('--data',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    if a.out.exists():raise FileExistsError('Preserve prior review copies; choose a fresh output directory')
    raw=a.data.read_bytes();rows=[json.loads(line) for line in raw.decode('utf-8').splitlines() if line.strip()]
    transformed=[];counts=collections.Counter();changed=0
    for row in rows:
        revised,found=prepare(row);transformed.append(revised);counts.update(found);changed+=bool(found)
    a.out.mkdir(parents=True)
    output=''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in transformed).encode('utf-8')
    (a.out/'review_candidates.jsonl').write_bytes(output)
    summary=dict(rows=len(rows),rows_changed=changed,redactions=dict(counts),source_sha256=hashlib.sha256(raw).hexdigest(),
        output_sha256=hashlib.sha256(output).hexdigest(),runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        public_release_approved=0,human_approved=0,
        limitations=['Conservative patterns do not find every name, address, account or credential.',
            'No row is cleared for publication by this script.',
            'Deadlines, amounts and required-action wording must be checked for preservation.',
            'Source rows remain unchanged; review copy retains source lineage.'])
    (a.out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8');print(json.dumps(summary,indent=2))

if __name__=='__main__':main()
