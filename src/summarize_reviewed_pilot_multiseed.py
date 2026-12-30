"""Aggregate the fixed six-run pilot; never publish private predictions."""
import hashlib
import json
import statistics
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEEDS = (42, 123, 2026)


def main():
    runs = []
    dev_hashes = set()
    reference_config = None
    training_balance = {}
    for arm in ('general', 'targeted'):
        train_path = ROOT / f'data/synthetic/final_assistant_reviewed_v1/{arm}.jsonl'
        training = [json.loads(s) for s in train_path.read_text(encoding='utf-8').splitlines() if s.strip()]
        training_balance[arm] = {k: dict(Counter(r[k] for r in training)) for k in ['label', 'language', 'domain']}
        for seed in SEEDS:
            directory = ROOT / f'runs/private/gliclass_reviewed30_{arm}_seed{seed}'
            manifest = json.loads((directory/'manifest.json').read_text())
            metrics = json.loads((directory/'metrics.json').read_text())
            config = {k: manifest[k] for k in ['model', 'revision', 'epochs', 'learning_rate',
                      'weight_decay', 'micro_batch', 'accumulation_steps', 'max_length',
                      'checkpoint_selection', 'label_order', 'label_descriptions', 'script_sha256',
                      'precision', 'packages']}
            if reference_config is None:
                reference_config = config
            elif config != reference_config:
                raise ValueError('Experiment configuration changed between runs')
            if not (manifest['train_rows'] == 30 and manifest['dev_rows'] == 36
                    and manifest['seed'] == seed and manifest['epochs'] == 5
                    and manifest['allow_ai_reviewed_synthetic']
                    and metrics['checkpoint_reload_verified'] and not metrics['final_test']):
                raise ValueError(f'Unexpected run contract: {directory.name}')
            dev_hashes.add(manifest['dev_sha256'])
            if hashlib.sha256(train_path.read_bytes()).hexdigest() != manifest['train_sha256']:
                raise ValueError('Training file changed since the run')
            runs.append(dict(arm=arm, seed=seed, model=manifest['model'], revision=manifest['revision'],
                             train_sha256=manifest['train_sha256'], dev_sha256=manifest['dev_sha256'],
                             runner_sha256=manifest['script_sha256'],
                             metrics_sha256=hashlib.sha256((directory/'metrics.json').read_bytes()).hexdigest(),
                             pretrained=metrics['pretrained'], finetuned=metrics['finetuned'],
                             training_seconds=metrics['training_seconds'],
                             peak_allocated_bytes=metrics['peak_allocated_bytes'],
                             optimizer_steps=metrics['optimizer_steps'], checkpoint_reload_verified=True))
    if len(dev_hashes) != 1:
        raise ValueError('Development data differed across runs')
    if training_balance['general'] != training_balance['targeted']:
        raise ValueError('Training marginal distributions differ')
    summaries = {}
    for arm in ('general', 'targeted'):
        scores = [r['finetuned']['macro_f1'] for r in runs if r['arm'] == arm]
        summaries[arm] = dict(mean_macro_f1=statistics.mean(scores), sample_sd_macro_f1=statistics.stdev(scores),
                              min_macro_f1=min(scores), max_macro_f1=max(scores))
    differences = []
    for seed in SEEDS:
        scores = {r['arm']: r['finetuned']['macro_f1'] for r in runs if r['seed'] == seed}
        differences.append(dict(seed=seed, targeted_minus_general=scores['targeted']-scores['general']))
    report = dict(stage='AI_reviewed_synthetic_pilot_historical_development_only',
                  training_rows_per_arm=30, training_balance=training_balance,
                  human_approved_training_rows=0, development_rows=36,
                  seeds=list(SEEDS), epochs=5, configuration=reference_config,
                  summaries=summaries, paired_seed_differences=differences,
                  runs=runs, final_test=False,
                  limitations=['Three seeds describe training variability, not population uncertainty.',
                               'Historical development set has been repeatedly inspected and evaluated.',
                               'Synthetic labels are assistant self-reviewed, not independent human gold.',
                               'Thirty rows per arm are a pilot, not the planned 2400-message experiment.',
                               'Arms differ in content design; this alone does not isolate every causal factor.',
                               'Fixed last epoch used; no best-seed selection.'])
    (ROOT/'results/gliclass_reviewed_pilot_multiseed.json').write_text(json.dumps(report, indent=2)+'\n')
    lines = ['# Reviewed synthetic pilot: three-seed GLiClass experiment', '',
             'Exploratory results on the same 36 historical real development messages. This is not a final-test result.', '',
             'Each arm contains30 assistant-reviewed synthetic messages:10/class,15 Hebrew and15 English,6/domain across five domains. These are the existing60-message pilot, not additional generation. Labels were self-reviewed by the assistant, not independently approved by a human.', '',
             'Full model weights were trained for five fixed epochs at learning rate1e-5, with batch1 and accumulation5 (30 optimizer updates/run). All six last-epoch checkpoints were saved and reloaded successfully. No best-seed selection. Pilot seeds42/123/2026 are separate from the planned final experiment seeds.', '',
             '| Seed | General macro-F1 | Targeted macro-F1 | Targeted minus general |',
             '|---|---:|---:|---:|']
    for d in differences:
        scores = {r['arm']: r['finetuned']['macro_f1'] for r in runs if r['seed'] == d['seed']}
        lines.append(f"| {d['seed']} | {scores['general']:.4f} | {scores['targeted']:.4f} | {d['targeted_minus_general']:+.4f} |")
    lines += ['', '| Arm | Mean macro-F1 | Sample standard deviation |', '|---|---:|---:|']
    for arm, s in summaries.items():
        lines.append(f"| {arm} | {s['mean_macro_f1']:.4f} | {s['sample_sd_macro_f1']:.4f} |")
    lines += ['', 'The standard deviation describes variation between three training seeds, not a confidence interval for real-world performance. The36 development messages have been repeatedly inspected and evaluated. Their small class counts and reuse prevent a confirmatory claim. Arm design also changes content; matching marginal counts does not isolate every causal factor.', '',
              'The JSON report contains each run\'s per-class precision/recall/F1, confusion matrix, source hashes, pinned model revision and configuration. Training seconds measure only the training loop, excluding loading, evaluation, saving and reload verification. Private predictions and checkpoints remain local.', '',
              'Reproduce with `python src/run_reviewed_pilot_multiseed.py` (fresh run directories required), then `python src/summarize_reviewed_pilot_multiseed.py`. Source guards check exact IDs, bodies and template groups against development, but do not prove semantic independence. No reserved/final-test data were used.', '']
    (ROOT/'docs/reviewed_pilot_multiseed.md').write_text('\n'.join(lines), encoding='utf-8')
    print(json.dumps({'summaries': summaries, 'paired_seed_differences': differences}, indent=2))


if __name__ == '__main__':
    main()
