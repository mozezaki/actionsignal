"""Reuse the frozen Qwen extraction prompt on the synthetic deadline diagnostic."""
import hashlib
import importlib.metadata
import json
import time
from pathlib import Path
from action_policy import decide, aware
from evaluate_extraction_development import SYSTEM, parse_facts
from evaluate_temporal_diagnostic import contrast_metrics
from train_gliclass import ROOT, model_input


def metrics(predictions):
    from sklearn.metrics import classification_report, confusion_matrix, f1_score, accuracy_score
    labels=['urgent','non_urgent','unclear']
    y=[r['true_label'] for r in predictions];p=[r['predicted_label'] for r in predictions]
    return dict(accuracy=accuracy_score(y,p),macro_f1=f1_score(y,p,labels=labels,average='macro',zero_division=0),
        per_class=classification_report(y,p,labels=labels,output_dict=True,zero_division=0),
        confusion_label_order=labels+['invalid'],confusion_matrix=confusion_matrix(y,p,labels=labels+['invalid']).tolist(),
        mean_seconds_per_message=sum(r['seconds'] for r in predictions)/len(predictions),
        peak_memory_measured=False)


def main():
    path=ROOT/'data/diagnostics/temporal_v1.jsonl'
    raw=path.read_bytes()
    expected=json.loads((ROOT/'results/temporal_diagnostic_v1.json').read_text())['dataset_sha256']
    if hashlib.sha256(raw).hexdigest()!=expected:raise ValueError('Diagnostic changed')
    rows=[json.loads(s) for s in raw.decode('utf-8').splitlines()]
    if any(r['source_type']!='synthetic' or r['training_eligible'] or r['human_approved'] for r in rows):raise ValueError('Wrong dataset')
    out=ROOT/'runs/diagnostics/temporal_extraction_v1'
    if out.exists():raise FileExistsError('Preserve first diagnostic extraction run')
    import torch
    from transformers import AutoTokenizer, AutoModelForCausalLM, set_seed
    if not torch.cuda.is_available():raise RuntimeError('CUDA required')
    set_seed(42);model_id='Qwen/Qwen3-4B-Instruct-2507'
    revision=json.loads((ROOT/'config/final_models.json').read_text())[model_id]['revision']
    options=dict(do_sample=False,max_new_tokens=320)
    manifest=dict(stage='assistant_authored_synthetic_diagnostic',final_test=False,model=model_id,revision=revision,
        dataset_sha256=expected,system_prompt=SYSTEM,options=options,seed=42,shots=0,max_input_tokens=8192,truncation=False,
        gpu=torch.cuda.get_device_name(),precision='bfloat16',
        runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        extraction_parser_sha256=hashlib.sha256((ROOT/'src/evaluate_extraction_development.py').read_bytes()).hexdigest(),
        policy_sha256=hashlib.sha256((ROOT/'src/action_policy.py').read_bytes()).hexdigest(),
        packages={n:importlib.metadata.version(n) for n in ['torch','transformers','scikit-learn']})
    out.mkdir(parents=True);(out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    tokenizer=AutoTokenizer.from_pretrained(model_id,revision=revision,local_files_only=True)
    model=AutoModelForCausalLM.from_pretrained(model_id,revision=revision,dtype=torch.bfloat16,
        device_map='cuda',attn_implementation='sdpa',use_kernels=False,local_files_only=True)
    model.eval();predictions=[]
    for index,row in enumerate(rows):
        rendered=tokenizer.apply_chat_template([dict(role='system',content=SYSTEM),dict(role='user',content=model_input(row))],
            tokenize=False,add_generation_prompt=True,enable_thinking=False)
        inputs=tokenizer(rendered,return_tensors='pt').to('cuda');count=inputs['input_ids'].shape[1]
        if count>8192:raise ValueError('No silent truncation')
        torch.cuda.synchronize();start=time.perf_counter()
        with torch.inference_mode():output=model.generate(**inputs,**options,pad_token_id=tokenizer.eos_token_id)
        torch.cuda.synchronize();seconds=time.perf_counter()-start
        response=tokenizer.decode(output[0,count:],skip_special_tokens=True);facts=None;error=None
        try:facts=parse_facts(response,row);label=decide(facts)
        except ValueError as exc:label='invalid';error=str(exc)
        result=dict(id=row['id'],true_label=row['label'],predicted_label=label,response=response,facts=facts,
            extraction_error=error,seconds=seconds,prompt_sha256=hashlib.sha256(rendered.encode()).hexdigest())
        predictions.append(result)
        with (out/'predictions.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(result,ensure_ascii=False)+'\n')
        if (index+1)%6==0:print(json.dumps(dict(completed=index+1)),flush=True)
    summarize(out)


def summarize(out):
    manifest=json.loads((out/'manifest.json').read_text())
    raw=(ROOT/'data/diagnostics/temporal_v1.jsonl').read_bytes()
    if hashlib.sha256(raw).hexdigest()!=manifest['dataset_sha256']:raise ValueError('Diagnostic changed')
    rows=[json.loads(s) for s in raw.decode('utf-8').splitlines()]
    predictions=[json.loads(s) for s in (out/'predictions.jsonl').read_text(encoding='utf-8').splitlines()]
    if len(predictions)!=24 or [(r['id'],r['label']) for r in rows]!=[(p['id'],p['true_label']) for p in predictions]:
        raise ValueError('Incomplete or mismatched predictions')
    required=[(r,p) for r,p in zip(rows,predictions) if r['authored_facts']['action_status']=='required']
    report=dict(stage='assistant_authored_synthetic_diagnostic',final_test=False,rows=len(rows),groups=4,
        manifest=manifest,summarizer_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        metrics=metrics(predictions),contrasts=contrast_metrics(rows,[p['predicted_label'] for p in predictions]),
        action_status_agreement=sum(bool(p['facts']) and p['facts']['action_status']==r['authored_facts']['action_status'] for r,p in zip(rows,predictions)),
        required_deadline_agreement=sum(bool(p['facts']) and aware(p['facts']['deadline_at'])==aware(r['authored_facts']['deadline_at']) for r,p in required),
        required_deadline_denominator=len(required),invalid_outputs=sum(p['predicted_label']=='invalid' for p in predictions),
        limitations=['Four assistant-authored situations; policy-derived labels are not human gold.',
            'The extraction prompt and parser are unchanged from the historical development experiment.',
            'Diagnostic designed after observing developmental weaknesses; not an independent final test.',
            'Explicit full dates and timezones simplify extraction. Natural messages may be much harder.',
            'Extraction plus a deterministic rule has more task-specific structure and compute than the direct classifier.',
            'No prompt repair or retry; invalid output counts as a failure.'])
    (out/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    (ROOT/'results/temporal_extraction_v1.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(dict(contrasts=report['contrasts'],invalid=report['invalid_outputs'])),flush=True)


if __name__=='__main__':main()
