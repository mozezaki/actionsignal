# Reviewed synthetic pilot: three-seed GLiClass experiment

Exploratory results on the same 36 historical real development messages. This is not a final-test result.

Each arm contains30 assistant-reviewed synthetic messages:10/class,15 Hebrew and15 English,6/domain across five domains. These are the existing60-message pilot, not additional generation. Labels were self-reviewed by the assistant, not independently approved by a human.

Full model weights were trained for five fixed epochs at learning rate1e-5, with batch1 and accumulation5 (30 optimizer updates/run). All six last-epoch checkpoints were saved and reloaded successfully. No best-seed selection. Pilot seeds42/123/2026 are separate from the planned final experiment seeds.

| Seed | General macro-F1 | Targeted macro-F1 | Targeted minus general |
|---|---:|---:|---:|
| 42 | 0.4453 | 0.4880 | +0.0427 |
| 123 | 0.5189 | 0.5801 | +0.0612 |
| 2026 | 0.5249 | 0.5362 | +0.0113 |

| Arm | Mean macro-F1 | Sample standard deviation |
|---|---:|---:|
| general | 0.4964 | 0.0443 |
| targeted | 0.5348 | 0.0461 |

The standard deviation describes variation between three training seeds, not a confidence interval for real-world performance. The36 development messages have been repeatedly inspected and evaluated. Their small class counts and reuse prevent a confirmatory claim. Arm design also changes content; matching marginal counts does not isolate every causal factor.

The JSON report contains each run's per-class precision/recall/F1, confusion matrix, source hashes, pinned model revision and configuration. Training seconds measure only the training loop, excluding loading, evaluation, saving and reload verification. Private predictions and checkpoints remain local.

Reproduce with `python src/run_reviewed_pilot_multiseed.py` (fresh run directories required), then `python src/summarize_reviewed_pilot_multiseed.py`. Source guards check exact IDs, bodies and template groups against development, but do not prove semantic independence. No reserved/final-test data were used.
