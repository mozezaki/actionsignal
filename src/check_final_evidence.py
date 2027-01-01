"""Check expanded public aggregate arithmetic without private data or ML dependencies."""
import json
import math
import statistics
import hashlib
from pathlib import Path
from evaluate_temporal_diagnostic import contrast_metrics
from action_policy import decide

ROOT=Path(__file__).resolve().parents[1]
LABELS=['urgent','non_urgent','unclear']


def check_run(run, support):
    cm=run['confusion_matrix']
    if len(cm)!=3 or any(len(row)!=3 for row in cm): raise ValueError('Expected3x3 confusion matrix')
    if any(type(v) is not int or v<0 for row in cm for v in row): raise ValueError('Invalid confusion count')
    if [sum(row) for row in cm]!=support: raise ValueError('Class support mismatch')
    f1=[]
    for i,label in enumerate(LABELS):
        predicted=sum(row[i] for row in cm)
        precision=cm[i][i]/predicted if predicted else 0
        recall=cm[i][i]/support[i] if support[i] else 0
        score=2*cm[i][i]/(support[i]+predicted) if support[i]+predicted else 0
        for key,value in [('precision',precision),('recall',recall),('f1-score',score),('support',support[i])]:
            if not math.isclose(run['per_class'][label][key],value,abs_tol=1e-12): raise ValueError('Per-class arithmetic mismatch')
        f1.append(score)
    if not math.isclose(statistics.mean(f1),run['macro_f1'],abs_tol=1e-12): raise ValueError('Macro-F1 mismatch')
    if 'accuracy' in run and not math.isclose(sum(cm[i][i] for i in range(3))/sum(support),run['accuracy'],abs_tol=1e-12):
        raise ValueError('Accuracy mismatch')


def main():
    names=['matched156_model_comparison','fixed30_update_comparison','temporal_v1_156',
           'matched1200_model_comparison','temporal_v1_1200']
    checked=0
    for name in names:
        result=json.loads((ROOT/f'results/{name}.json').read_text())
        if result['final_test'] is not False or result['label_order']!=LABELS: raise ValueError('Evidence scope changed')
        expected=12 if name.startswith('matched') else 6
        if len(result['runs'])!=expected: raise ValueError('Incomplete runs')
        identities={(r.get('model','gliclass'),r['arm'],r['seed']) for r in result['runs']}
        models=['gliclass','tfidf'] if expected==12 else ['gliclass']
        if identities!={(m,a,s) for m in models for a in ['general','targeted'] for s in [42,123,2026]}:
            raise ValueError('Missing or duplicate seed/arm')
        for run in result['runs']:
            check_run(run,[8,12,4] if name.startswith('temporal') else [6,19,11]);checked+=1
    print(f'Validated{checked} expanded/fixed-update/temporal runs: support, per-class metrics, accuracy, macro-F1 and complete seed coverage.')
    examples=json.loads((ROOT/'results/temporal_prediction_examples.json').read_text(encoding='utf-8'))
    source=ROOT/'data/diagnostics/temporal_v1.jsonl'
    if hashlib.sha256(source.read_bytes()).hexdigest()!=examples['source_sha256']:raise ValueError('Example source changed')
    rows=[json.loads(s) for s in source.read_text(encoding='utf-8').splitlines()]
    exported=examples['examples']
    if len(exported)!=24 or len({r['id'] for r in exported})!=24:raise ValueError('Missing/duplicate examples')
    for row,ex in zip(rows,exported):
        if any(row[k]!=ex[k] for k in ['id','text','subject','received_at','variant','language']):raise ValueError('Example input changed')
        if row['label']!=ex['policy_label'] or row['source_type']!='synthetic':raise ValueError('Example provenance changed')
        facts=ex['qwen_extracted_facts']
        if ('invalid' if facts is None else decide(facts))!=ex['predictions']['qwen_extraction_policy']:
            raise ValueError('Extracted facts/policy output mismatch')
    temporal=json.loads((ROOT/'results/temporal_v1_1200.json').read_text())
    for run in temporal['runs']:
        key=f"gliclass_{run['arm']}_seed{run['seed']}"
        if contrast_metrics(rows,[r['predictions'][key] for r in exported])!=run['contrasts']:raise ValueError('Example contrasts differ')
    q=json.loads((ROOT/'results/temporal_extraction_v1.json').read_text())
    if contrast_metrics(rows,[r['predictions']['qwen_extraction_policy'] for r in exported])!=q['contrasts']:
        raise ValueError('Qwen example contrasts differ')
    print('Validated all24 public synthetic inputs and recorded predictions against diagnostic aggregates.')


if __name__=='__main__':main()
