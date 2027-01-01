"""Combine a saved prefix and completed continuation without hiding batch changes."""
import argparse,hashlib,json
from collections import Counter
from pathlib import Path
def load(p):return [json.loads(s) for s in p.read_text(encoding='utf-8').splitlines() if s.strip()]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def validate(rows,parts):
    allpred=[];base=parts[0][0]
    invariant=['candidate_sha256','model','revision','prompt_sha256','max_input_tokens','max_new_tokens','do_sample','seed']
    for manifest,predictions in parts:
        if any(manifest[k]!=base[k] for k in invariant):raise ValueError('Incompatible inference contracts')
        if manifest.get('start_index',0)!=len(allpred):raise ValueError('Gap or overlap in inference parts')
        allpred.extend(predictions)
    if [r['id'] for r in rows]!=[r['id'] for r in allpred]:raise ValueError('IDs incomplete, duplicated, or reordered')
    return allpred
def main():
    p=argparse.ArgumentParser();p.add_argument('--pool',type=Path,required=True);p.add_argument('--parts',type=Path,nargs='+',required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    rows=load(a.pool/'candidates.jsonl');parts=[];evidence=[]
    for folder in a.parts:
        m=json.loads((folder/'manifest.json').read_text(encoding='utf-8'));pred=load(folder/'predictions.jsonl')
        if m['candidate_sha256']!=digest(a.pool/'candidates.jsonl'):raise ValueError('Pool changed')
        if folder==a.parts[-1]:
            summary=json.loads((folder/'summary.json').read_text(encoding='utf-8'))
            if summary['rows']!=len(pred) or summary['predictions_sha256']!=digest(folder/'predictions.jsonl'):raise ValueError('Continuation incomplete')
        parts.append((m,pred));evidence.append(dict(directory=folder.name,start_index=m.get('start_index',0),actual_rows=len(pred),original_requested_rows=m['rows'],batch_size=m['batch_size'],manifest_sha256=digest(folder/'manifest.json'),predictions_sha256=digest(folder/'predictions.jsonl'),runner_sha256=m['runner_sha256']))
    predictions=validate(rows,parts);base=parts[0][0]
    if a.out.exists():raise FileExistsError('Preserve existing merged screen')
    a.out.mkdir()
    manifest={k:base[k] for k in ['model','revision','candidate_sha256','prompt_sha256','system_prompt','max_input_tokens','max_new_tokens','do_sample','seed']}
    manifest.update(stage='combined_local_model_screened_real_development_only',rows=len(rows),parts=evidence,
        reason_for_batch_change='Longer email batches pressured local GPU memory; saved each prefix, verified batch size 2, then continued at batch size 4.',
        human_approved=False,assistant_full_text_review=False,final_test=False,training_eligible=False,generation_input_allowed=False)
    (a.out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    dest=a.out/'predictions.jsonl';dest.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in predictions),encoding='utf-8')
    summary=dict(rows=len(predictions),decisions=dict(Counter(r['decision'] for r in predictions)),
        contract_sha256=digest(a.out/'manifest.json'),predictions_sha256=digest(dest),parts=evidence,
        runner_sha256=digest(Path(__file__)),local_model_review_only=True,assistant_full_text_review=False,
        human_approved=0,training_rows_added=0,final_test_rows=0,
        limitation='Provisional local AI annotations; batch size differs by source segment and may affect numerical outputs.')
    (a.out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8');print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
