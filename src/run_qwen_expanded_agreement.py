"""Frozen local Qwen comparisons against AI references, never independent human gold."""
import argparse
import hashlib
import importlib.metadata
import json
import time
from collections import Counter
from pathlib import Path
from prepare_expanded_ai_agreement import ROOT,digest,load
from run_expanded_ai_agreement import REFERENCES,PLAN as BASE_PLAN,assert_contract,summarize
from evaluate_qwen_development import SYSTEM as DIRECT_SYSTEM,choose_examples,messages_for,parse_label
from evaluate_extraction_development import SYSTEM as EXTRACT_SYSTEM,parse_facts
from action_policy import decide
from train_gliclass import model_input

PLAN=ROOT/'results/qwen_expanded_agreement_plan.json'
EXAMPLES=ROOT/'data/generated/urgency_realistic_pilot_reviewed_v1/general.jsonl'
CONTROL=ROOT/'data/private/development36_adjudicated_v1.jsonl'
VARIANTS=['qwen3_zero','qwen3_three','qwen3_extract','qwen35_zero']


def make_plan():
    base=json.loads(BASE_PLAN.read_text(encoding='utf-8'));rows=load(REFERENCES);assert_contract(base,rows)
    old=json.loads((ROOT/'runs/private/qwen3_legacy_development_v1/manifest.json').read_text())
    old_extract=json.loads((ROOT/'runs/private/qwen3_extraction_development_v1/manifest.json').read_text())
    examples=choose_examples(load(EXAMPLES))
    if digest(EXAMPLES)!=old['examples_sha256'] or [r['id'] for r in examples]!=old['example_ids']:
        raise ValueError('Historical examples changed')
    if old['system_prompt']!=DIRECT_SYSTEM or old_extract['system_prompt']!=EXTRACT_SYSTEM:
        raise ValueError('Do not tune historical prompts on expanded outcomes')
    if digest(CONTROL)!=old['dev_sha256'] or old_extract['dev_sha256']!=old['dev_sha256']:
        raise ValueError('Historical control changed')
    if any(r.get('source_type')!='synthetic' for r in examples):raise ValueError('Only synthetic few-shot examples allowed')
    config=json.loads((ROOT/'config/final_models.json').read_text())
    paths={'qwen3_zero':'qwen3_legacy_development_v1/zero_shot_predictions.jsonl',
           'qwen3_three':'qwen3_legacy_development_v1/three_shot_predictions.jsonl',
           'qwen3_extract':'qwen3_extraction_development_v1/predictions.jsonl'}
    variants={}
    for variant in VARIANTS:
        model='Qwen/Qwen3.5-4B' if variant=='qwen35_zero' else 'Qwen/Qwen3-4B-Instruct-2507'
        variants[variant]=dict(model=model,revision=config[model]['revision'],shots=3 if variant=='qwen3_three' else 0,
            max_new_tokens=320 if variant=='qwen3_extract' else 64,do_sample=False,
            historical_control_required=variant in paths,
            historical_prediction_path=paths.get(variant),
            historical_prediction_sha256=digest(ROOT/'runs/private'/paths[variant]) if variant in paths else None)
    sources=['run_qwen_expanded_agreement.py','run_expanded_ai_agreement.py','evaluate_qwen_development.py',
             'evaluate_extraction_development.py','action_policy.py','train_gliclass.py']
    return dict(stage='qwen_expanded_ai_reference_agreement',final_test=False,independent_human_gold=False,
        reference_rows=len(rows),reference_labels=base['reference_labels'],reference_sources=base['reference_sources'],
        comparison_groups=base['comparison_groups'],reference_sha256=digest(REFERENCES),base_plan_sha256=digest(BASE_PLAN),
        code_sha256={name:digest(ROOT/'src'/name) for name in sources},
        example_file_sha256=digest(EXAMPLES),example_ids=[r['id'] for r in examples],example_languages=old['example_languages'],
        control_sha256=digest(CONTROL),variants=variants,variant_order=VARIANTS,
        prompts=dict(direct=DIRECT_SYSTEM,extraction=EXTRACT_SYSTEM),
        seed=42,max_input_tokens=8192,truncation=False,enable_thinking=False,batch_size=1,precision='bfloat16',
        warmup_rows=5,latency_excludes_loading_and_tokenization=True,local_files_only=True,
        bootstrap=base['uncertainty'],
        paired_comparisons=['qwen3_three minus qwen3_zero','qwen3_extract minus qwen3_three',
            'qwen35_zero minus qwen3_zero','qwen3_three minus each of the six GLiClass checkpoints'],
        invalid_policy='Count malformed output, unsupported evidence and policy-validation failures as invalid errors; no repair/retry.',
        context='Amendment frozen after the twelve TF-IDF/GLiClass agreement runs, before any new Qwen prediction on these references.',
        limitations=base['limitations']+[
            'Qwen3.5 initially screened the source pool. Its agreement with assistant-reviewed labels can retain model-family annotation bias.',
            'The new Qwen3.5 zero-shot comparison has no historical 36-row control; its frozen local revision and same direct prompt are recorded.',
            'All historical three-shot examples are Hebrew while this reference set is historical English; examples are not replaced to improve scores.',
            'Extraction has a larger output budget than direct classification; compare latency and invalid outputs, not only agreement.',
            'Paired intervals are descriptive with no multiplicity correction; no confirmatory significance claim.'])


def decode_result(variant,raw,row):
    if variant!='qwen3_extract':
        label=parse_label(raw)
        return label,None,'invalid_label_json' if label=='invalid' else None
    try:
        facts=parse_facts(raw,row)
        return decide(facts),facts,None
    except (ValueError,TypeError) as exc:return 'invalid',None,str(exc)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--plan-only',action='store_true')
    parser.add_argument('--variant',choices=VARIANTS)
    parser.add_argument('--run-root',type=Path)
    parser.add_argument('--allow-ai-reference-agreement',action='store_true')
    parser.add_argument('--resume',action='store_true')
    args=parser.parse_args();contract=make_plan()
    if args.plan_only:
        if PLAN.exists():
            if json.loads(PLAN.read_text(encoding='utf-8'))!=contract:raise ValueError('Frozen plan changed')
        else:PLAN.write_text(json.dumps(contract,indent=2)+'\n',encoding='utf-8')
        print('Frozen four-variant Qwen AI-reference plan; no predictions made.');return
    if not args.allow_ai_reference_agreement or not args.variant or not args.run_root:
        raise ValueError('Explicit variant, run root and AI-reference mode required')
    if not PLAN.exists() or json.loads(PLAN.read_text(encoding='utf-8'))!=contract:raise ValueError('Plan missing or changed')
    rows=load(REFERENCES);examples=choose_examples(load(EXAMPLES));settings=contract['variants'][args.variant]
    folder=args.run_root/args.variant
    identity=dict(stage=contract['stage'],variant=args.variant,plan_sha256=digest(PLAN),
        reference_sha256=digest(REFERENCES),model=settings['model'],revision=settings['revision'],
        final_test=False,independent_human_gold=False,reference_labels_are_model_inputs=False)
    if folder.exists():
        if not args.resume:raise FileExistsError('Inspect before explicit resume')
        if json.loads((folder/'identity.json').read_text())!=identity:raise ValueError('Resume contract changed')
        if (folder/'metrics.json').exists():raise FileExistsError('Completed variant; do not rerun')
    else:
        if args.resume:raise ValueError('No run exists to resume')
        folder.mkdir(parents=True);(folder/'identity.json').write_text(json.dumps(identity,indent=2)+'\n')
    dest=folder/'predictions.jsonl';prior=load(dest) if dest.exists() else []
    if len(prior)>len(rows) or [r['id'] for r in prior]!=[r['id'] for r in rows[:len(prior)]]:
        raise ValueError('Saved predictions are not an unchanged prefix')
    if any(p['reference_label']!=r['label'] or p['comparison_group']!=r['comparison_group'] for p,r in zip(prior,rows)):
        raise ValueError('Saved reference metadata changed')
    import torch
    from transformers import AutoTokenizer,AutoModelForCausalLM,set_seed
    if not torch.cuda.is_available():raise RuntimeError('CUDA required; no external fallback')
    set_seed(42);torch.backends.cuda.enable_cudnn_sdp(False)
    model_id=settings['model'];revision=settings['revision']
    tokenizer=AutoTokenizer.from_pretrained(model_id,revision=revision,local_files_only=True)
    loader=AutoModelForCausalLM
    if args.variant=='qwen35_zero':
        from transformers import Qwen3_5ForCausalLM
        loader=Qwen3_5ForCausalLM
    model=loader.from_pretrained(model_id,revision=revision,local_files_only=True,dtype=torch.bfloat16,
        device_map='cuda',attn_implementation='sdpa',use_kernels=False)
    model.eval()
    def infer(row):
        messages=([dict(role='system',content=EXTRACT_SYSTEM),dict(role='user',content=model_input(row))]
            if args.variant=='qwen3_extract' else messages_for(row,examples if args.variant=='qwen3_three' else []))
        rendered=tokenizer.apply_chat_template(messages,tokenize=False,add_generation_prompt=True,enable_thinking=False)
        inputs=tokenizer(rendered,return_tensors='pt').to('cuda');width=int(inputs['input_ids'].shape[1])
        if width>contract['max_input_tokens']:raise ValueError('No silent truncation')
        torch.cuda.synchronize();torch.cuda.reset_peak_memory_stats();started=time.perf_counter()
        with torch.inference_mode():output=model.generate(**inputs,max_new_tokens=settings['max_new_tokens'],do_sample=False,pad_token_id=tokenizer.eos_token_id)
        torch.cuda.synchronize();seconds=time.perf_counter()-started
        generated=output[0,width:];raw=tokenizer.decode(generated,skip_special_tokens=True)
        label,facts,error=decode_result(args.variant,raw,row)
        return dict(id=row['id'],predicted_label=label,response=raw,facts=facts,parse_error=error,
            seconds=seconds,input_tokens=width,output_tokens=len(generated),input_truncated=False,
            peak_allocated_bytes=torch.cuda.max_memory_allocated(),prompt_sha256=hashlib.sha256(rendered.encode()).hexdigest())
    control_reproduced=None
    if settings['historical_control_required']:
        expected=load(ROOT/'runs/private'/settings['historical_prediction_path']);controls=load(CONTROL)
        predictions=[]
        for i,row in enumerate(controls):
            predictions.append(infer(row))
            if (i+1)%6==0:print(json.dumps(dict(variant=args.variant,control_completed=i+1)),flush=True)
        control_reproduced=[(p['id'],p['predicted_label']) for p in predictions]==[(p['id'],p['predicted_label']) for p in expected]
        (folder/'control_predictions.jsonl').write_text(''.join(json.dumps(p,ensure_ascii=False)+'\n' for p in predictions),encoding='utf-8')
        if not control_reproduced:raise RuntimeError('Historical control labels differ; stop before expanded scoring')
    for row in rows[:5]:infer(row)
    attempt=dict(identity,packages={n:importlib.metadata.version(n) for n in ['torch','transformers','scikit-learn']},
        gpu=torch.cuda.get_device_name(),resume_from_rows=len(prior),historical_control_labels_reproduced=control_reproduced)
    attempt_path=folder/f'attempt_{len(prior):04d}.json'
    if attempt_path.exists():raise FileExistsError('Attempt at this prefix already recorded; inspect before retry')
    attempt_path.write_text(json.dumps(attempt,indent=2)+'\n',encoding='utf-8')
    predictions=list(prior)
    with dest.open('a',encoding='utf-8') as output:
        for i,row in enumerate(rows[len(prior):],len(prior)):
            item=infer(row);item.update(reference_label=row['label'],comparison_group=row['comparison_group'])
            output.write(json.dumps(item,ensure_ascii=False)+'\n');output.flush();predictions.append(item)
            if (i+1)%30==0:print(json.dumps(dict(variant=args.variant,completed=i+1,total=len(rows))),flush=True)
    result=dict(identity,rows=len(rows),metrics=summarize(predictions),
        structural_errors=dict(Counter(p['parse_error'] for p in predictions if p['parse_error'])),
        action_status_counts=dict(Counter(p['facts']['action_status'] for p in predictions if p['facts'])),
        historical_control_labels_reproduced=control_reproduced,
        predictions_sha256=digest(dest),max_input_tokens_observed=max(p['input_tokens'] for p in predictions),
        mean_output_tokens=sum(p['output_tokens'] for p in predictions)/len(predictions))
    (folder/'metrics.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(variant=args.variant,rows=len(rows),agreement_macro_f1=result['metrics']['agreement_macro_f1'],invalid=result['metrics']['invalid_outputs'])),flush=True)


if __name__=='__main__':main()
