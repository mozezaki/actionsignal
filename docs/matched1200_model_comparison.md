# Matched1,200-per-arm development comparison

All twelve frozen runs completed: six full-weight GLiClass fine-tunes and six TF-IDF fits. Evaluation uses the same36 previously seen real messages (6urgent,19non-urgent,11unclear). This is development evidence, not an independent final test.

| Model / arm |30 training rows|156 training rows|1,200 training rows|Seed SD at1,200|
|---|---:|---:|---:|---:|
|gliclass / general|0.496|0.478|0.423|0.064|
|gliclass / targeted|0.535|0.468|0.411|0.008|
|tfidf / general|0.433|0.333|0.391|0.000|
|tfidf / targeted|0.368|0.310|0.411|0.000|

Scores are three-seed mean macro-F1. No best-seed result is selected. The same model revision, five epochs, learning rate, precision, sequence length and last-epoch rule were used. At1,200 rows each neural run takes1,200 optimizer steps and6,000 example presentations; all1,200 unique training rows were seen and all six saved checkpoints reloaded correctly.

This is not a controlled size-only learning curve: generation method/content and optimizer updates changed with size. The additions contain substantial template reuse. General triplets use different tasks; targeted triplets retain a task and alter action/timing. Both arms use matched generation methods and class/language/domain counts.

## Reproduce

```powershell
python src/expand_synthetic_2400.py
python src/run_matched1200.py --plan-only
python src/run_matched1200.py --model tfidf
python src/run_matched1200.py --model gliclass
python src/summarize_matched1200.py
```

The private development file is required for model runs. Existing run paths are never overwritten. Public aggregate arithmetic can be checked without the private messages using `python src/check_final_evidence.py`. Data and trainer hashes are frozen in `results/matched1200_experiment_plan.json`; detailed aggregate results are in `results/matched1200_model_comparison.json`. The99 newly reviewed emails were not used here.


## Diagnostic and error follow-up

The unchanged 24-row, four-family temporal diagnostic produced 0/4 correct missing-receipt decisions in every run. Two general-arm seeds handled 1/4 expected 49-to-48-hour transitions; the other four runs handled none. No run classified all six variants correctly in any family. Optional decoys scored 3-4/4, and resolved messages 4/4. This is a small synthetic diagnostic, not natural-message performance.

General-arm urgent recall averaged 72.2%, but urgent precision was only 35.4%; false-urgent counts were 13, 9 and 4 across seeds. Targeted recall averaged 55.6%, precision 34.6%, with 5, 7 and 7 false urgents. A higher urgent recall is therefore not a free improvement.

All nine posthoc, per-seed paired family-bootstrap 95% intervals include zero. They condition on 35 provisional groups in the same 36 reused development messages. They neither establish equivalence nor certify test independence. No confirmatory significance claim is made.

Reproduce the follow-up after all checkpoints exist:

```powershell
python src/evaluate_temporal_diagnostic.py --training-count 1200
python src/summarize_expansion_errors.py --include1200
python src/bootstrap_expansion_comparisons.py --expanded-count 1200
python src/check_final_evidence.py
```

Reports: `results/temporal_v1_1200.json`, `results/expansion1200_error_comparison.json`, `results/expansion1200_family_bootstrap.json`. The diagnostic refuses to overwrite an existing run directory.
