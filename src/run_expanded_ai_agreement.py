"""Score fixed systems against private AI references; this is not a human-gold test."""
import argparse
import gc
import hashlib
import importlib.metadata
import json
import time
from collections import Counter
from pathlib import Path
from train_gliclass import ROOT,LABELS,DESCRIPTIONS,model_input
from prepare_expanded_ai_agreement import digest,load

PLAN=ROOT/'results/expanded_ai_agreement_plan.json'
REFERENCES=ROOT/'data/private/expanded_ai_agreement_v1/references.jsonl'


def summarize(predictions):
    from sklearn.metrics import accuracy_score,classification_report,confusion_matrix,f1_score
    y=[r['reference_label'] for r in predictions];p=[r['predicted_label'] for r in predictions]
    return dict(rows=len(y),agreement_macro_f1=float(f1_score(y,p,labels=LABELS,average='macro',zero_division=0)),
        agreement_accuracy=float(accuracy_score(y,p)),
        per_class=classification_report(y,p,labels=LABELS,output_dict=True,zero_division=0),
        confusion_label_order=LABELS+['invalid'],confusion_matrix=confusion_matrix(y,p,labels=LABELS+['invalid']).tolist(),
        invalid_outputs=p.count('invalid'),mean_seconds_per_message=sum(r['seconds'] for r in predictions)/len(y),
        inference_seconds=sum(r['seconds'] for r in predictions),peak_allocated_bytes=max(r['peak_allocated_bytes'] for r in predictions),
        truncated_rows=sum(r.get('input_truncated',False) for r in predictions))


def assert_contract(plan,rows):
    if plan['final_test'] or plan['independent_human_gold']:raise ValueError('Wrong evaluation scope')
    if digest(REFERENCES)!=plan['reference_sha256']:raise ValueError('Frozen references changed')
    if digest(ROOT/'src/train_gliclass.py')!=plan['model_input_code_sha256']:raise ValueError('Input formatter changed')
    if len(rows)!=plan['reference_rows'] or dict(Counter(r['label'] for r in rows))!=plan['reference_labels']:
        raise ValueError('Reference support mismatch')
    if len({r['comparison_group'] for r in rows})!=plan['comparison_groups']:raise ValueError('Groups changed')
    for r in rows:
        if r['label_origin']!='assistant_full_text_review' or r['split']!='development_only' or not r['assistant_semantic_review']:
            raise ValueError('Reference provenance changed')
        if any(r.get(k) for k in ['human_approved','independent_human_gold','training_eligible','final_test_eligible','generation_input_allowed']):
            raise ValueError('Do not promote AI reference approvals')


def save_run(folder,manifest,predictions,control_reproduced,extra=None):
    metrics=summarize(predictions)
    report=dict(model=manifest['model'],arm=manifest['arm'],seed=manifest['seed'],
        final_test=False,independent_human_gold=False,reference_sha256=manifest['reference_sha256'],
        historical_control_reproduced=control_reproduced,metrics=metrics,**(extra or {}))
    (folder/'metrics.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(model=manifest['model'],arm=manifest['arm'],seed=manifest['seed'],
        completed=len(predictions),agreement_macro_f1=metrics['agreement_macro_f1'],truncated_rows=metrics['truncated_rows'])),flush=True)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--model',choices=['tfidf','gliclass'],required=True)
    parser.add_argument('--run-root',type=Path,required=True)
    parser.add_argument('--allow-ai-reference-agreement',action='store_true')
    args=parser.parse_args()
    if not args.allow_ai_reference_agreement:raise ValueError('Explicit exploratory AI-reference mode required; never human-gold evaluation')
    plan=json.loads(PLAN.read_text(encoding='utf-8'));rows=load(REFERENCES);assert_contract(plan,rows)
    common=dict(stage=plan['stage'],final_test=False,independent_human_gold=False,
        plan_sha256=digest(PLAN),runner_sha256=digest(Path(__file__)),reference_sha256=digest(REFERENCES),
        allow_ai_reference_agreement=True)
    args.run_root.mkdir(parents=True,exist_ok=True)
    frozen=args.run_root/'execution_contract.json'
    if frozen.exists():
        if json.loads(frozen.read_text())!=common:raise ValueError('Execution code or frozen plan changed')
    else:frozen.write_text(json.dumps(common,indent=2)+'\n',encoding='utf-8')
    jobs=[(arm,seed,args.run_root/f'{args.model}_{arm}_seed{seed}') for arm in ['general','targeted'] for seed in plan['seeds']]
    if any(folder.exists() for _,_,folder in jobs):raise FileExistsError('Inspect existing runs; never overwrite or silently retry')
    control_path=ROOT/'data/private/development36_adjudicated_v1.jsonl'
    legacy=json.loads((ROOT/'results/matched1200_experiment_plan.json').read_text())
    if digest(control_path)!=legacy['development_sha256']:raise ValueError('Historical control changed')
    control_rows=load(control_path)
    for arm,seed,folder in jobs:
        train_path=ROOT/f'data/synthetic/matched2400_v1/{arm}.jsonl'
        if digest(train_path)!=plan['arm_sha256'][arm]:raise ValueError('Frozen training changed')
        folder.mkdir()
        manifest=dict(common,model=args.model,arm=arm,seed=seed,reference_rows=len(rows),
            train_sha256=digest(train_path),control_sha256=digest(control_path),
            packages={n:importlib.metadata.version(n) for n in ['scikit-learn','torch','transformers','gliclass']},
            reference_labels_are_model_inputs=False,source_bodies_public=False,
            timing=plan['timing'])
        if args.model=='tfidf':
            from sklearn.feature_extraction.text import TfidfVectorizer
            from sklearn.linear_model import LogisticRegression
            from sklearn.pipeline import make_pipeline
            train=load(train_path)
            settings=plan['tfidf']
            model=make_pipeline(TfidfVectorizer(analyzer=settings['analyzer'],ngram_range=tuple(settings['ngram_range']),min_df=settings['min_df']),
                LogisticRegression(C=settings['C'],class_weight=settings['class_weight'],max_iter=settings['max_iter'],random_state=seed))
            started=time.perf_counter();model.fit([model_input(r) for r in train],[r['label'] for r in train]);fit_seconds=time.perf_counter()-started
            original=json.loads((ROOT/f'runs/private/tfidf_reviewed1200_{arm}_seed{seed}.json').read_text(encoding='utf-8'))
            old_pred=model.predict([model_input(r) for r in control_rows]).tolist()
            if [(r['id'],p) for r,p in zip(control_rows,old_pred)]!=[(r['id'],r['prediction']) for r in original['predictions']]:
                raise RuntimeError('Historical TF-IDF control does not reproduce')
            for row in rows[:5]:model.predict([model_input(row)])
            (folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
            predictions=[]
            with (folder/'predictions.jsonl').open('w',encoding='utf-8') as output:
                for row in rows:
                    text=model_input(row);started=time.perf_counter();pred=model.predict([text])[0];elapsed=time.perf_counter()-started
                    item=dict(id=row['id'],comparison_group=row['comparison_group'],reference_label=row['label'],
                        predicted_label=str(pred),seconds=elapsed,peak_allocated_bytes=0,input_truncated=False)
                    predictions.append(item);output.write(json.dumps(item)+'\n')
            save_run(folder,manifest,predictions,True,dict(fit_seconds=fit_seconds))
            del model;gc.collect();continue
        import torch
        from transformers import AutoTokenizer,set_seed
        from gliclass import GLiClassModel
        from gliclass.data_processing import GLiClassDataset,DataCollatorWithPadding,AugmentationConfig
        if not torch.cuda.is_available():raise RuntimeError('CUDA required')
        set_seed(seed);torch.backends.cuda.enable_cudnn_sdp(False)
        source=ROOT/f'runs/private/gliclass_reviewed1200_{arm}_seed{seed}'
        expected=next(c for c in plan['checkpoints'] if c['arm']==arm and c['seed']==seed)
        if digest(source/'manifest.json')!=expected['source_manifest_sha256']:raise ValueError('Source checkpoint manifest changed')
        for name,sha in expected['files'].items():
            if digest(source/'checkpoint'/name)!=sha:raise ValueError('Checkpoint file changed')
        model=GLiClassModel.from_pretrained(source/'checkpoint',local_files_only=True,use_kernels=False).to(device='cuda',dtype=torch.float32)
        tokenizer=AutoTokenizer.from_pretrained(source/'checkpoint',local_files_only=True)
        model.config.problem_type='single_label_classification';model.model.num_labels=3;model.eval()
        collator=DataCollatorWithPadding(device='cuda')
        def dataset(items,limit):
            # A constant dummy target satisfies dataset formatting; labels are removed before inference.
            records=[dict(text=model_input(r),all_labels=list(DESCRIPTIONS),true_labels=[DESCRIPTIONS[0]]) for r in items]
            return GLiClassDataset(records,tokenizer,AugmentationConfig(enabled=False),max_length=limit,
                problem_type='single_label_classification',architecture_type=model.config.architecture_type,
                prompt_first=model.config.prompt_first,shuffle_labels=False)
        def infer(ds,index):
            batch={k:v.to('cuda') if isinstance(v,torch.Tensor) else v for k,v in collator([ds[index]]).items() if k!='labels'}
            torch.cuda.synchronize();started=time.perf_counter()
            with torch.inference_mode(),torch.autocast('cuda',dtype=torch.bfloat16):logits=model(**batch).logits.float()
            torch.cuda.synchronize();elapsed=time.perf_counter()-started
            pred='invalid' if logits.shape!=(1,3) or not torch.isfinite(logits).all() else LABELS[int(logits.argmax(-1).item())]
            return pred,elapsed
        control=dataset(control_rows,384)
        old_pred=[infer(control,i)[0] for i in range(len(control_rows))]
        original=load(source/'finetuned_predictions.jsonl')
        if [(r['id'],p) for r,p in zip(control_rows,old_pred)]!=[(r['id'],r['predicted_label']) for r in original]:
            raise RuntimeError('Historical GLiClass control does not reproduce')
        ds=dataset(rows,384);full=dataset(rows,16384)
        full_lengths=[len(full[i]['input_ids']) for i in range(len(rows))]
        if any(n>=16384 for n in full_lengths):raise ValueError('Length diagnostic cap reached')
        for i in range(5):infer(ds,i)
        torch.cuda.reset_peak_memory_stats()
        manifest.update(gpu=torch.cuda.get_device_name(),settings=plan['gliclass'],
                        measured_truncated_rows=sum(n>384 for n in full_lengths),max_untruncated_input_tokens=max(full_lengths))
        (folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
        predictions=[]
        with (folder/'predictions.jsonl').open('w',encoding='utf-8') as output:
            for i,row in enumerate(rows):
                pred,elapsed=infer(ds,i)
                item=dict(id=row['id'],comparison_group=row['comparison_group'],reference_label=row['label'],
                    predicted_label=pred,seconds=elapsed,peak_allocated_bytes=torch.cuda.max_memory_allocated(),
                    input_truncated=full_lengths[i]>384,input_tokens_before_truncation=full_lengths[i])
                predictions.append(item);output.write(json.dumps(item)+'\n');output.flush()
                if (i+1)%100==0:print(json.dumps(dict(model='gliclass',arm=arm,seed=seed,completed=i+1)),flush=True)
        save_run(folder,manifest,predictions,True)
        del model,ds,full,control,collator;gc.collect();torch.cuda.empty_cache()


if __name__=='__main__':main()
