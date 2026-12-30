# Matched reviewed-pilot model comparison

Both model families use exactly the same30 training messages per arm and36 previously seen real development messages. Source hashes are checked for every paired run. Input fields are receipt timestamp, subject and body. No final-test data were evaluated.

| Model | Arm | Mean macro-F1 | Seed sample SD |
|---|---|---:|---:|
| Character TF-IDF + logistic regression | general | 0.4333 | 0.0000 |
| Fine-tuned GLiClass | general | 0.4964 | 0.0443 |
| Character TF-IDF + logistic regression | targeted | 0.3683 | 0.0000 |
| Fine-tuned GLiClass | targeted | 0.5348 | 0.0461 |

TF-IDF uses character3–5grams, balanced logistic regression C=1, max_iter=2000 and default lbfgs. Seeds42/123/2026 are recorded, but this solver is effectively deterministic here; zero seed variation is not certainty about real-world performance. GLiClass uses five fixed epochs and full-weight training. No best seed was selected.

In this pilot, targeted training improves GLiClass mean macro-F1 but reduces TF-IDF macro-F1. The observed effect is model-dependent; these data do not support a universal benefit from targeted generation.

These results are exploratory. Both arms have only30 assistant-self-reviewed synthetic rows. The36 real development messages have been reused throughout development. Final conclusions require larger training arms and genuinely held-out human-reviewed real evaluation.

Reproduce with `python src/run_reviewed_tfidf_multiseed.py`, then `python src/summarize_reviewed_model_comparison.py`. The GLiClass aggregate must already exist. Full per-class results and confusion matrices are in `results/reviewed_pilot_model_comparison.json`; message-level predictions stay private.
