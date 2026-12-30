# GLiClass historical-data training pilot

Full-weight fine-tuning now runs on the local RTX 5070 Ti. Both saved checkpoints
were reloaded and their probe logits matched the in-memory model. This is an
exploratory experiment on historical data, not the final evaluation.

## Results

All three systems use the same 36 previously seen development messages:
6 urgent, 19 non-urgent and 11 unclear. Each trained arm uses 15 previously
human-reviewed synthetic examples. Label order in saved confusion matrices is
urgent, non_urgent, unclear; rows are truth and columns are predictions.

| System | Accuracy | Macro-F1 | Urgent recall | Unclear recall |
|---|---:|---:|---:|---:|
| Pretrained GLiClass | 22/36 (61.1%) | 0.4602 | 6/6 | 0/11 |
| General examples, fine-tuned | 17/36 (47.2%) | 0.4593 | 3/6 | 8/11 |
| Targeted examples, fine-tuned | 14/36 (38.9%) | 0.3978 | 3/6 | 8/11 |

The pretrained model never predicted unclear. Fine-tuning increased unclear
recall but misclassified more non-urgent examples. The targeted arm did worse
than the general arm. These results do not support a targeted-data improvement
claim. They establish that the training and checkpoint pipeline works and expose
a failure mode to investigate with larger approved data.

One seed and 15 examples per arm cannot establish a stable ranking. These are
historical arms, not the planned 1,200-per-arm controlled dataset. The seen
development set cannot support an independent generalization claim.

## Fixed configuration and reproducibility

- Pinned model: knowledgator/gliclass-multilang-mini at
  0bd888b6c3ef9fca5f0a9d407bddfbbc7623486b.
- Seed 42; five fixed epochs; last-epoch checkpoint; no early stopping.
- AdamW, learning rate 1e-5, weight decay 0.01, micro-batch 1,
  accumulation 5, clipping 1.0; 15 optimizer updates per arm.
- Float32 weights and optimizer state, bfloat16 autocast; maximum length 384.
- Same receipt/subject/message fields and fixed label descriptions in both arms.
- Peak allocated GPU memory: approximately 5.70 GB per training run.
- Training loop: 3.77 seconds general, 3.86 seconds targeted. These timings
  exclude loading, evaluation, checkpoint saving and reload verification.
- Deterministic GPU algorithms were not enforced; a seed is not a promise of
  bit-identical results across hardware/library versions.

Exact configurations, package versions, input/script hashes, per-class results,
losses and confusion matrices are in `results/gliclass_legacy_development.json`.
Private message-level predictions and checkpoints remain local under `runs/private/`.
Private evaluation data are not redistributed, so outsiders cannot reproduce
these exact private-data scores from the public repository alone.

```powershell
.\.venv\Scripts\python.exe src\train_gliclass.py --train data\generated\urgency_realistic_pilot_reviewed_v1\general.jsonl --dev data\private\development36_adjudicated_v1.jsonl --run runs\private\gliclass_legacy_general_seed42
.\.venv\Scripts\python.exe src\train_gliclass.py --train data\generated\urgency_realistic_pilot_reviewed_v1\targeted.jsonl --dev data\private\development36_adjudicated_v1.jsonl --run runs\private\gliclass_legacy_targeted_seed42
python src\summarize_gliclass_pilot.py
```

Run directories must be new; preserve existing runs instead of overwriting them.
Six fixture tests check that the loader rejects unreviewed rows, reserved test
rows, duplicates, missing classes and cross-partition ID/text/family overlap.
These checks do not replace a semantic family audit or prove annotator identity.
