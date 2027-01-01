"""Record targeted full-text assistant review separately from the quality sample."""
import argparse,hashlib,json
from collections import Counter
from pathlib import Path
from record_remaining_desktop_review import load_decisions
ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser();p.add_argument('--review-dir',type=Path,required=True);a=p.parse_args();folder=a.review_dir
    rows=[json.loads(s) for s in (folder/'selected.jsonl').read_text(encoding='utf-8').splitlines()]
    decisions=load_decisions(folder);selection=json.loads((folder/'selection.json').read_text(encoding='utf-8'))
    if len(rows)!=selection['rows'] or len(rows)!=len(decisions):raise ValueError('Incomplete review')
    dest=folder/'assistant_reference.jsonl'
    if dest.exists():raise FileExistsError('Preserve frozen review')
    refs=[]
    for r,(code,domain,reason) in zip(rows,decisions):
        refs.append(dict(id=r['id'],source=r['source'],label={'U':'urgent','N':'non_urgent','C':'unclear','H':None,'E':None}[code],
            decision={'H':'hold','E':'exclude'}.get(code,'keep'),domain=domain,reason=reason,reviewer_type='assistant_ai',
            assistant_semantic_review=True,human_approved=False,training_eligible=False,final_test_eligible=False,
            generation_input_allowed=False,development_exposed=True))
    dest.write_text(''.join(json.dumps(r)+'\n' for r in refs),encoding='utf-8')
    report=dict(full_text_rows=len(refs),labels=dict(Counter(r['label'] for r in refs if r['label'])),
        decisions=dict(Counter(r['decision'] for r in refs)),source_counts=dict(Counter(r['source'] for r in refs)),
        selected_sha256=hashlib.sha256((folder/'selected.jsonl').read_bytes()).hexdigest(),
        reference_sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        human_approved=0,training_rows_added=0,final_test_rows_added=0,
        limitations=['Targeted immediate-action phrase selection, with one email per selected mailbox; not a representative sample.',
            'Full bodies were read, including quoted history. Urgency wording alone did not determine labels.',
            'Assistant AI annotations, not independent human gold. Privacy exclusions are preserved.',
            'These cases are disjoint from the 120-case quality sample and 40-case pilot.'])
    for path in [folder/'summary.json',ROOT/'results/real_scale_urgency_review.json']:path.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
