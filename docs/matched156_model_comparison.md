# Expanded matched training experiment

30 December 2026. Development evidence only; no independent final test.

All 312 accepted new synthetic rows were frozen into two training arms of 156. Each arm contains 52 rows per class and 78 per language. This bundle copies existing accepted rows; it does not add 312 new examples to the inventory. Labels are assistant self-reviewed, not human gold.

We trained both character TF-IDF/logistic regression and full-weight GLiClass on each arm with seeds 42, 123 and 2026. GLiClass retained the earlier learning rate, five epochs and fixed last checkpoint; all six saved checkpoints passed reload verification. The same 36 previously seen real development messages were evaluated. No best seed was selected.

| Model / arm | Earlier 30/arm macro-F1 | Expanded 156/arm macro-F1 | Expanded seed SD |
|---|---:|---:|---:|
| GLiClass general | 0.496 | 0.478 | 0.083 |
| GLiClass targeted | 0.535 | 0.468 | 0.040 |
| TF-IDF general | 0.433 | 0.333 | 0.000 |
| TF-IDF targeted | 0.368 | 0.310 | 0.000 |

More synthetic rows did not improve mean development performance in this experiment. The earlier targeted-arm advantage for GLiClass did not persist: paired differences were +0.063, +0.008 and -0.101, averaging -0.010. The deterministic TF-IDF solver's repeated seeds are not independent replications.

This is not a controlled estimate of dataset size alone: five epochs now yield 160 optimizer updates rather than 30, and the added batches change the content and authoring-method mix. Seed SD measures training variability, not population uncertainty. The small development set has been reused repeatedly. Do not infer that synthetic data generally harms performance, or tune against a claimed final test.

The result strengthens the case for obtaining real reviewed validation data before further scale-up. Preserve the negative findings and investigate class errors and time reasoning before claiming benefit from the planned 2,400-row dataset.

The [class error analysis](expansion_error_analysis.md) separates the losses: general expansion reduced urgent recall, while targeted expansion shifted predictions toward unclear and reduced non-urgent recall. These distributions do not establish a causal explanation.

The [paired family-bootstrap analysis](expansion_uncertainty.md) found that all nine per-seed descriptive intervals include zero. The lower expanded means are observed development outcomes, not an established population-level decline or proof that one arm is superior.

## Frozen temporal diagnostic

The six expanded checkpoints were evaluated without retraining on the same 24 synthetic diagnostic rows (four situations). Every checkpoint scored 0/4 on the expected 49-to-48-hour label transition, 0/4 complete boundary triplets, and 0/4 missing-receipt cases. The expanded deadline training therefore did not fix these measured weaknesses. This diagnostic has assistant-derived labels, was designed after observing development failures, and is not real held-out accuracy. Full per-run metrics are in `results/temporal_v1_156.json`; the original30/arm diagnostic remains preserved.

## Reproduction and evidence

From the pinned local environment, with the private development file available:

```powershell
python src/prepare_matched312.py
python src/run_matched156.py --model gliclass
python src/run_matched156.py --model tfidf
python src/summarize_matched156.py
python src/evaluate_temporal_diagnostic.py --training-count 156
```

Preparation and model runners refuse to overwrite previous bundles/runs. Do not rerun blindly. The committed frozen bundle can be used directly, skipping preparation. Private development data and model predictions are intentionally excluded from GitHub; outsiders cannot reproduce these real-data scores from the public repository alone.

Evidence: `results/matched312_training_manifest.json`, `results/matched156_model_comparison.json`, `data/synthetic/matched312_v1/manifest.json`. The aggregate includes all per-class results, confusion matrices, hashes and run settings. The 24-row synthetic temporal diagnostic is separate from real development accuracy.
