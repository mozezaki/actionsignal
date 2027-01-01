"""Publish measured predictions for the already-public synthetic diagnostic only."""
import hashlib
import json
from pathlib import Path
from evaluate_temporal_diagnostic import contrast_metrics

ROOT=Path(__file__).resolve().parents[1]
EXPECTED='91bb9d79fd7961a23c4cf5d7363a49d7d82989b8d389dae037f0b7548033c4a6'


def load(path):
    return [json.loads(s) for s in path.read_text(encoding='utf-8').splitlines() if s.strip()]


def aligned(rows, predictions):
    if len(predictions)!=len(rows) or len({p['id'] for p in predictions})!=len(rows):
        raise ValueError('Missing or duplicate predictions')
    by_id={p['id']:p for p in predictions}
    if set(by_id)!={r['id'] for r in rows}:raise ValueError('Prediction IDs differ')
    ordered=[by_id[r['id']] for r in rows]
    if any(r['label']!=p['true_label'] for r,p in zip(rows,ordered)):raise ValueError('Gold mismatch')
    return ordered


def main():
    source=ROOT/'data/diagnostics/temporal_v1.jsonl'
    assert hashlib.sha256(source.read_bytes()).hexdigest()==EXPECTED
    rows=load(source)
    assert len(rows)==24 and all(r['source_type']=='synthetic' for r in rows)
    evidence=json.loads((ROOT/'results/temporal_v1_1200.json').read_text())
    systems={};hashes={}
    for arm in ['general','targeted']:
        for seed in [42,123,2026]:
            name=f'gliclass_{arm}_seed{seed}'
            path=ROOT/f'runs/diagnostics/temporal_v1_1200/{arm}_seed{seed}.jsonl'
            systems[name]=aligned(rows,load(path));hashes[name]=hashlib.sha256(path.read_bytes()).hexdigest()
            expected=next(r for r in evidence['runs'] if r['arm']==arm and r['seed']==seed)
            assert contrast_metrics(rows,[p['predicted_label'] for p in systems[name]])==expected['contrasts']
    path=ROOT/'runs/diagnostics/temporal_extraction_v1/predictions.jsonl'
    qwen=aligned(rows,load(path));systems['qwen_extraction_policy']=qwen
    hashes['qwen_extraction_policy']=hashlib.sha256(path.read_bytes()).hexdigest()
    q_report=json.loads((ROOT/'results/temporal_extraction_v1.json').read_text())
    assert contrast_metrics(rows,[p['predicted_label'] for p in qwen])==q_report['contrasts']
    exported=[]
    for i,row in enumerate(rows):
        exported.append(dict(id=row['id'],family=row['template_group'],variant=row['variant'],
            language=row['language'],subject=row['subject'],text=row['text'],received_at=row['received_at'],
            policy_label=row['label'],predictions={name:values[i]['predicted_label'] for name,values in systems.items()},
            qwen_extracted_facts=qwen[i]['facts']))
    report=dict(stage='public_synthetic_diagnostic_examples',final_test=False,rows=24,
        source_sha256=EXPECTED,prediction_sha256=hashes,examples=exported,
        limitations=['All24 diagnostic rows are included, not just favorable examples.',
            'Assistant-authored synthetic policy labels; not human gold or naturally received messages.',
            'Designed after development failures; no independent final-test claim.',
            'Six neural predictions per row are repeated measurements, not six independent messages.',
            'Qwen facts are model outputs, not authoritative facts. No private message bodies were read.'])
    (ROOT/'results/temporal_prediction_examples.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    lines=['# Recorded predictions on public synthetic examples','',
        'These are measured outputs from saved runs, not invented illustrative predictions. All24 rows and all six GLiClass checkpoints are included in [the JSON evidence](../results/temporal_prediction_examples.json). The cases are synthetic and development-designed; no real-message accuracy claim follows.','',
        'The same required-message body can receive different policy labels when its receipt changes. A model that always predicts urgent may get the48h example right while failing the49h and missing-receipt variants. Correct predictions alone do not prove time reasoning.','',
        'G/T columns are general/targeted training arms at1,200 examples each; seeds are listed explicitly. Q is Qwen extraction plus policy.','',
        '| Family / variant | Policy | G42 | G123 | G2026 | T42 | T123 | T2026 | Q |',
        '|---|---|---|---|---|---|---|---|---|']
    short={'urgent':'U','non_urgent':'N','unclear':'C','invalid':'invalid'}
    for r in exported:
        lines.append('|'+r['id'].replace('temporal_v1_','')+'|'+short[r['policy_label']]+'|'+
                     '|'.join(short[r['predictions'][name]] for name in systems)+'|')
    lines+=['','U = urgent; N = non-urgent; C = unclear.','',
        '## Exact input and model output examples','']
    chosen=[exported[0],exported[1],exported[3],exported[4]]
    chosen.extend(r for r in exported if r['predictions']['qwen_extraction_policy']!=r['policy_label'])
    for r in chosen:
        lines += [f'### {r["id"]}', '',f'Receipt: `{r["received_at"]}`. Subject: {r["subject"]}.','',r['text'],'',
                  f'Policy label: **{r["policy_label"]}**. Qwen extraction+policy: **{r["predictions"]["qwen_extraction_policy"]}**. GLiClass predictions for every seed are in the table above.','',
                  'Extracted facts (measured model output):','```json',json.dumps(r['qwen_extracted_facts'],ensure_ascii=False,indent=2),'```','']
    lines+=['The detailed examples cover a deadline boundary, missing receipt, an optional decoy, and the observed Qwen failure. Selection is explanatory and posthoc; the complete table prevents hiding other outcomes.',
            '', 'Rebuild with `python src/export_temporal_examples.py` when the saved diagnostic prediction files are available. The exported JSON/Markdown are readable without those local files. No training data or model parameters are changed by this export.',
            '', 'In the Hebrew optional-questionnaire failure, Qwen extracted `action_status=required` even though its quoted evidence says the questionnaire is optional. The policy then returned urgent for the short remaining time. This identifies an extraction error; it does not establish which internal feature caused the model to make it.']
    (ROOT/'docs/recorded_prediction_examples.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(dict(exported_rows=len(exported),systems=len(systems),private_messages_read=False)))


if __name__=='__main__':main()
