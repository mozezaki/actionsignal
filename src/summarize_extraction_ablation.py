"""Aggregate extraction ablation and descriptive paired development uncertainty."""
import hashlib
import json
from pathlib import Path

from paired_bootstrap import paired_family_bootstrap

ROOT=Path(__file__).resolve().parents[1]


def read(path):return json.loads(path.read_text(encoding='utf-8'))


def jsonl(path):return [json.loads(s) for s in path.read_text(encoding='utf-8').splitlines() if s.strip()]


def main():
    dev_path=ROOT/'data/private/development36_adjudicated_v1.jsonl'
    dev=jsonl(dev_path);dev_hash=hashlib.sha256(dev_path.read_bytes()).hexdigest()
    base=ROOT/'runs/private/qwen3_legacy_development_v1'
    extraction=ROOT/'runs/private/qwen3_extraction_development_v1'
    manifests=[read(folder/'manifest.json') for folder in [base,extraction]]
    for manifest in manifests:
        if manifest['dev_sha256']!=dev_hash or manifest['final_test']:raise ValueError('Wrong development run')
    for key in ['model','revision','seed','precision']:
        if manifests[0][key]!=manifests[1][key]:raise ValueError('Unmatched ablation configuration')
    paths={'direct_zero_shot':base/'zero_shot_predictions.jsonl',
           'direct_three_shot':base/'three_shot_predictions.jsonl',
           'extraction_policy_zero_shot':extraction/'predictions.jsonl'}
    aligned={}
    for name,path in paths.items():
        rows=jsonl(path);lookup={r['id']:r for r in rows}
        if len(rows)!=len(dev) or set(lookup)!={r['id'] for r in dev}:raise ValueError('Incomplete predictions')
        if any(lookup[r['id']]['true_label']!=r['label'] for r in dev):raise ValueError('Gold mismatch')
        aligned[name]=[lookup[r['id']]['predicted_label'] for r in dev]
    truth=[r['label'] for r in dev];families=[r['template_group'] for r in dev]
    uncertainty={}
    for left,right in [('direct_zero_shot','direct_three_shot'),
                       ('direct_zero_shot','extraction_policy_zero_shot'),
                       ('direct_three_shot','extraction_policy_zero_shot')]:
        uncertainty[f'{right}_minus_{left}']=paired_family_bootstrap(
            truth,aligned[left],aligned[right],families)
    direct=read(base/'metrics.json')['results'];extracted=read(extraction/'metrics.json')
    report=dict(final_test=False,stage='historical_development_only',dev_sha256=dev_hash,
        direct_zero_shot=direct['zero_shot'],direct_three_shot=direct['three_shot'],
        extraction_policy=extracted,extraction_manifest=manifests[1],
        paired_family_bootstrap=uncertainty,
        limitations=['Historical source-family IDs are used as provided; grouping is not proof of independence.',
            'Bootstrap intervals describe resampling this seen development sample, not independent final performance.',
            'No seed variability is measured for greedy inference.',
            'Semantic extraction accuracy is unknown without human fact annotations.',
            'Direct/extraction comparison changes output schema and token budget as well as decision method.'])
    (ROOT/'results/extraction_development_ablation.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(extraction_macro_f1=extracted['metrics']['macro_f1'],
        structural_errors=extracted['structural_errors'],uncertainty=uncertainty),indent=2))


if __name__=='__main__':main()
