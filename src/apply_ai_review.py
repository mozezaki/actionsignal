"""Apply explicit assistant decisions without impersonating human annotation."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

LABELS={'urgent','non_urgent','unclear'}


def apply(source,decisions,source_hash,synthetic):
    lookup={r['id']:r for r in source}
    if len(lookup)!=len(source) or len(decisions)!=len(source) or {d['id'] for d in decisions}!=set(lookup):
        raise ValueError('Exactly one explicit decision per source row required')
    output=[]
    for d in decisions:
        if d['decision'] not in {'accept','revise','exclude'} or d.get('label') not in LABELS or not d.get('note','').strip():
            raise ValueError('Explicit decision, valid label and review note required')
        original=lookup[d['id']]
        if synthetic and original.get('source_type')!='synthetic':raise ValueError('Only synthetic data can enter this training path')
        row=dict(original)
        row.update({k:d[k] for k in ['subject','text','evidence'] if k in d})
        if synthetic and (not row.get('evidence') or row['evidence'] not in row['text']):raise ValueError('Literal evidence required')
        excluded=d['decision']=='exclude'
        row.update(label=None if excluded else d['label'],reviewer='ChatGPT assistant',reviewer_type='ai',
            human_approved=False,annotation_status='ai_excluded' if excluded else 'ai_reviewed',
            review_note=d['note'],review_source_sha256=source_hash,
            review_decision=d['decision'],first_pass_accepted=d['decision']=='accept',
            training_eligible=synthetic and not excluded,split='train' if synthetic and not excluded else 'unassigned',
            qa_status='assistant_semantic_review',reviewed_at='2026-12-30',
            reviewed_text_changed=row['text']!=original['text'] or row.get('subject')!=original.get('subject'),
            status='reviewed_synthetic' if synthetic else 'provisional_ai_labeled_real',
            independent_human_gold=False)
        if not synthetic:
            # Privacy cleanup is deterministic and does not change required-action clauses.
            cleaned=re.sub(r'(?im)(Anti-phishing\s*\n\s*)[^\s\n]+',r'\1[SECURITY_MARKER]',row['text'])
            cleaned=re.sub(r'(?m)^\s*Y[A-Za-z0-9]{20,}\s*$', '[TRACKING_IDENTIFIER]',cleaned)
            cleaned=re.sub(r'\n(?:[ \t\r]*\n){2,}','\n\n',cleaned)
            row['text']=cleaned.strip()
            row['privacy_review_type']='assistant_screened_not_human_reconfirmed'
            row['privacy_cleanup_applied']=row['text']!=original['text']
            row['generation_input_allowed']=False
        output.append(row)
    return output


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,required=True);p.add_argument('--decisions',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True);p.add_argument('--synthetic',action='store_true');a=p.parse_args()
    if a.out.exists():raise ValueError('Fresh output directory required')
    raw=a.source.read_bytes();source=[json.loads(s) for s in raw.decode('utf-8').splitlines() if s.strip()]
    decisions=json.loads(a.decisions.read_text(encoding='utf-8'))
    rows=apply(source,decisions,hashlib.sha256(raw).hexdigest(),a.synthetic)
    summary=dict(source_rows=len(source),reviewed_rows=len(rows),reviewer_type='ai',human_approved=0,
        first_pass_accepted=sum(r['first_pass_accepted'] for r in rows),
        revised=sum(r['review_decision']=='revise' for r in rows),excluded=sum(r['label'] is None for r in rows),
        labels=dict(Counter(r['label'] for r in rows if r['label'])),
        training_eligible=sum(r['training_eligible'] for r in rows),independent_human_gold=0,
        source_sha256=hashlib.sha256(raw).hexdigest(),decisions_sha256=hashlib.sha256(a.decisions.read_bytes()).hexdigest(),
        authorization='Daniel explicitly delegated both pending reviews to the assistant on30December2026.',
        limitations=['Assistant review is not human approval or independent inter-annotator agreement.',
            'Synthetic review is non-blind self-review; proposed labels and original authorship were known.',
            'Real AI labels remain provisional and cannot be reported as human gold.'])
    if a.synthetic:
        summary['by_arm']={arm:dict(rows=sum(r['arm']==arm for r in rows),
            first_pass_accepted=sum(r['arm']==arm and r['first_pass_accepted'] for r in rows),
            labels=dict(Counter(r['label'] for r in rows if r['arm']==arm))) for arm in ['general','targeted']}
        summary['exact_duplicate_bodies']=len(rows)-len({' '.join(r['text'].casefold().split()) for r in rows})
    a.out.mkdir(parents=True)
    (a.out/'reviewed.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),encoding='utf-8')
    (a.out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
