# Receipt timestamp masking: development ablation

Three fixed targeted GLiClass checkpoints (seeds42/123/2026), trained on30 AI-reviewed synthetic rows each, evaluated on the same36 historical development messages. The full-input controls exactly reproduced every original predicted class. No retraining or final-test access.

Receipt timestamps were present in 36 of 36 source rows. The intervention replaces only received_at with None, rendered as Received: unknown. Labels, subjects, bodies and class descriptions remain fixed.

| Seed | Receipt present macro-F1 | Receipt hidden macro-F1 | Hidden minus present | Changed predictions |
|---|---:|---:|---:|---:|
| 42 | 0.4880 | 0.4961 | +0.0081 | 11/36 |
| 123 | 0.5801 | 0.5551 | -0.0250 | 6/36 |
| 2026 | 0.5362 | 0.4710 | -0.0652 | 6/36 |

Mean macro-F1 changes from 0.5348 to 0.5074 when receipt time is hidden (-0.0274). Masking hurts two seeds and slightly improves one. This shows sensitivity to the input field; it does not establish correct deadline arithmetic or a reliable population effect.

The sample was not selected as a timestamp-dependent challenge set and has been repeatedly used for development. Gold labels intentionally stay fixed after masking, even though less information can make the task ambiguous. The planned dedicated contrast benchmark remains outstanding.

The checkpoint loader emitted a model-type warning; all full-input control predictions nonetheless matched the saved original evaluations exactly. This is a functional control check, not proof about all library behavior.

Reproduce: `python src/evaluate_receipt_ablation.py` with the three targeted checkpoint directories present and a fresh ablation output path. Aggregate per-class results and confusion matrices: `results/receipt_masking_development_ablation.json`. Private predictions remain local.
