"""Aggregate matched historical development runs without publishing private rows."""
import hashlib
import json
from pathlib import Path

from train_gliclass import LABELS

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def jsonl(path):
    return [json.loads(s) for s in path.read_text(encoding='utf-8').splitlines() if s.strip()]


def main():
    from sklearn.metrics import accuracy_score, f1_score, classification_report, confusion_matrix
    private=ROOT/'runs/private'
    dev_path=ROOT/'data/private/development36_adjudicated_v1.jsonl'
    dev=jsonl(dev_path)
    expected_hash=hashlib.sha256(dev_path.read_bytes()).hexdigest()
    by_id={r['id']:r for r in dev}
    predictions={}; configurations={}
    for arm in ['general','targeted']:
        folder=private/f'gliclass_legacy_{arm}_seed42'
        manifest=read(folder/'manifest.json')
        if manifest['dev_sha256']!=expected_hash: raise ValueError('Development source mismatch')
        name=f'gliclass_{arm}'
        predictions[name]=jsonl(folder/'finetuned_predictions.jsonl')
        configurations[name]=manifest
        if arm=='general': predictions['gliclass_pretrained']=jsonl(folder/'pretrained_predictions.jsonl')
        baseline=read(private/f'tfidf_legacy_{arm}_seed42.json')
        if baseline['eval_sha256']!=expected_hash or baseline['train_sha256']!=manifest['train_sha256']:
            raise ValueError('Baseline inputs do not match neural model inputs')
        predictions[f'tfidf_{arm}']=[dict(id=r['id'],true_label=r['gold'],predicted_label=r['prediction'])
                                    for r in baseline['predictions']]
        configurations[f'tfidf_{arm}']={k:v for k,v in baseline.items() if k not in ['predictions','metrics','confusion_matrix']}
    qfolder=private/'qwen3_legacy_development_v1'
    manifest=read(qfolder/'manifest.json')
    if manifest['dev_sha256']!=expected_hash: raise ValueError('Qwen development mismatch')
    configurations['qwen3']={k:v for k,v in manifest.items() if k!='example_ids'}
    for variant in ['zero_shot','three_shot']:
        predictions[f'qwen3_{variant}']=jsonl(qfolder/f'{variant}_predictions.jsonl')
    predictions['always_non_urgent']=[dict(id=r['id'],true_label=r['label'],predicted_label='non_urgent') for r in dev]
    results={}
    for name,rows in predictions.items():
        if len(rows)!=len(dev) or {r['id'] for r in rows}!=set(by_id): raise ValueError('Incomplete or duplicated predictions')
        if any(r['true_label']!=by_id[r['id']]['label'] for r in rows): raise ValueError('Gold labels changed')
        slices={}
        for language in ['all','he','en']:
            selected=[r for r in rows if language=='all' or by_id[r['id']].get('language')==language]
            if not selected: continue
            truth=[r['true_label'] for r in selected]; pred=[r['predicted_label'] for r in selected]
            slices[language]=dict(n=len(selected),accuracy=accuracy_score(truth,pred),
                macro_f1=f1_score(truth,pred,labels=LABELS,average='macro',zero_division=0),
                per_class=classification_report(truth,pred,labels=LABELS,output_dict=True,zero_division=0),
                confusion_matrix=confusion_matrix(truth,pred,labels=LABELS+['invalid']).tolist(),
                invalid_outputs=pred.count('invalid'),
                urgent_false_negatives=sum(t=='urgent' and p!='urgent' for t,p in zip(truth,pred)),
                urgent_false_positives=sum(t!='urgent' and p=='urgent' for t,p in zip(truth,pred)))
        results[name]=slices
    report=dict(stage='historical_development_only',final_test=False,dev_sha256=expected_hash,
                confusion_label_order=LABELS+['invalid'],results=results,configurations=configurations,
                qwen_runtime=read(qfolder/'metrics.json'),
                limitations=['Previously seen development data; not independent final test evidence.',
                    'Only 15 reviewed training examples per arm and one seed.',
                    'Three fixed few-shot examples come from the general training arm.',
                    'Language slices are small and use a fixed three-class macro average, including absent classes.',
                    'No confidence interval or stable ranking claim is made.'])
    (ROOT/'results/legacy_model_comparison.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({name:{'accuracy':value['all']['accuracy'],'macro_f1':value['all']['macro_f1']}
                      for name,value in results.items()},indent=2))


if __name__ == '__main__': main()
