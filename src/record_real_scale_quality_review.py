"""Freeze assistant full-text annotations and compare with a completed local model run."""
import argparse,hashlib,json
from collections import Counter
from pathlib import Path
from record_remaining_desktop_review import load_decisions
ROOT=Path(__file__).resolve().parents[1]
def load(p):return [json.loads(s) for s in p.read_text(encoding='utf-8').splitlines() if s.strip()]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument('--review-dir',type=Path,required=True);p.add_argument('--screen',type=Path);a=p.parse_args();folder=a.review_dir
    dest=folder/'assistant_reference.jsonl'
    if not a.screen:
        if dest.exists():raise FileExistsError('Reference already frozen')
        rows=load(folder/'selected.jsonl');decisions=load_decisions(folder)
        if len(rows)!=120 or len(decisions)!=120:raise ValueError('Incomplete full-text review')
        references=[]
        for r,(code,domain,reason) in zip(rows,decisions):
            references.append(dict(id=r['id'],source=r['source'],label={'U':'urgent','N':'non_urgent','C':'unclear','E':None,'H':None}[code],
                decision={'E':'exclude','H':'hold'}.get(code,'keep'),domain=domain,reason=reason,
                reviewer_type='assistant_ai',assistant_semantic_review=True,human_approved=False,
                training_eligible=False,final_test_eligible=False,generation_input_allowed=False,development_exposed=True))
        dest.write_text(''.join(json.dumps(r)+'\n' for r in references),encoding='utf-8')
        summary=dict(full_text_rows=120,labels=dict(Counter(r['label'] for r in references if r['label'])),
            decisions=dict(Counter(r['decision'] for r in references)),source_counts=dict(Counter(r['source'] for r in references)),
            selected_sha256=digest(folder/'selected.jsonl'),reference_sha256=digest(dest),
            model_predictions_shown_during_reference_review=False,pilot_rows_excluded=40,
            human_approved=0,limitation='Assistant AI reference, not independent human gold. Both the pool and review are development-exposed.')
        (folder/'reference_manifest.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    else:
        frozen=json.loads((folder/'reference_manifest.json').read_text(encoding='utf-8'))
        if digest(dest)!=frozen['reference_sha256']:raise ValueError('Frozen reference changed')
        completed=json.loads((a.screen/'summary.json').read_text(encoding='utf-8'))
        if digest(a.screen/'predictions.jsonl')!=completed['predictions_sha256']:raise ValueError('Incomplete screen')
        refs=load(dest);preds={r['id']:r for r in load(a.screen/'predictions.jsonl')};pairs=[];disagreements=[]
        for r in refs:
            m=preds[r['id']];same_decision=r['decision']==m['decision']
            same_label=r['label']==m.get('label') if r['decision']=='keep' and m['decision']=='keep' else None
            pair=dict(id=r['id'],source=r['source'],assistant_decision=r['decision'],assistant_label=r['label'],model_decision=m['decision'],model_label=m.get('label'),decision_agreement=same_decision,label_agreement=same_label)
            pairs.append(pair)
            if not same_decision or same_label is False:disagreements.append(pair)
        (folder/'model_comparison.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in pairs),encoding='utf-8')
        (folder/'disagreements.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in disagreements),encoding='utf-8')
        comparable=[r for r in pairs if r['label_agreement'] is not None]
        summary=dict(**frozen,model_predictions_sha256=completed['predictions_sha256'],
            decision_matches=sum(r['decision_agreement'] for r in pairs),
            both_keep_rows=len(comparable),label_matches=sum(r['label_agreement'] for r in comparable),
            label_agreement_fraction=sum(r['label_agreement'] for r in comparable)/len(comparable) if comparable else None,
            confusion_counts=dict(Counter(r['assistant_label']+' -> '+r['model_label'] for r in comparable)),
            differing_cases=len(disagreements),runner_sha256=digest(Path(__file__)),
            interpretation='Annotation agreement between two AI reviewers, not classifier test accuracy. Only three urgent reference cases; no reliable urgent performance estimate.')
        for path in [folder/'summary.json',ROOT/'results/real_scale_annotation_quality.json']:path.write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
