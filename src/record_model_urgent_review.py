"""Record explicit assistant checks of model-urgent suggestions; never report as accuracy."""
import argparse,hashlib,json
from collections import Counter
from pathlib import Path
from record_remaining_desktop_review import load_decisions
ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser();p.add_argument('--review-dir',type=Path,required=True);a=p.parse_args();folder=a.review_dir
    rows=[json.loads(s) for s in (folder/'selected.jsonl').read_text(encoding='utf-8').splitlines()]
    decisions=load_decisions(folder)
    if len(rows)!=len(decisions):raise ValueError('Incomplete urgent review')
    refs=[]
    for r,(code,domain,reason) in zip(rows,decisions):
        refs.append(dict(id=r['id'],source=r['source'],label={'U':'urgent','N':'non_urgent','C':'unclear','H':None,'E':None}[code],
            decision={'H':'hold','E':'exclude'}.get(code,'keep'),domain=domain,reason=reason,
            reviewer_type='assistant_ai',assistant_semantic_review=True,human_approved=False,training_eligible=False,
            final_test_eligible=False,generation_input_allowed=False,development_exposed=True))
    dest=folder/'assistant_reference.jsonl'
    if dest.exists():raise FileExistsError('Preserve completed review')
    dest.write_text(''.join(json.dumps(r)+'\n' for r in refs),encoding='utf-8')
    summary=dict(full_text_rows=len(rows),labels=dict(Counter(r['label'] for r in refs if r['label'])),
        decisions=dict(Counter(r['decision'] for r in refs)),source_counts=dict(Counter(r['source'] for r in refs)),
        selected_sha256=hashlib.sha256((folder/'selected.jsonl').read_bytes()).hexdigest(),
        reference_sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        human_approved=0,training_rows_added=0,final_test_rows_added=0,
        limitations=['Selected on model urgent predictions, not a representative accuracy sample.',
            'Disjoint from the 120-case quality sample and 88-case focused review; may overlap the development pilot.',
            'Reserved-linked similarity components are excluded. All supplied bodies are read before decisions.',
            'Assistant AI corrections are development annotations, not independent human gold.'])
    for p in [folder/'summary.json',ROOT/'results/real_scale_urgent_prediction_review.json']:p.write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
