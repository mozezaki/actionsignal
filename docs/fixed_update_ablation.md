# Fixed optimizer-update ablation

Specified30 December2026 after the expanded experiment, before observing these new runs. This is a development diagnostic, not a preregistered final study.

Question: does capping optimization reduce the decline observed with the expanded training pool? Keep the frozen156-row arm, seeds42/123/2026, model revision, learning rate, accumulation5, input format and36-row development snapshot. Stop after exactly30 optimizer updates, versus160 in the full five-epoch expanded run. Save the last update, never select a checkpoint or seed using scores.

At30 updates, each run processes150 distinct examples from its156-row arm. Six rows are omitted by seeded shuffle. The old30-row pilot also processed150 examples, repeating each of30 rows across five epochs. This holds update count and example presentations constant against the old pilot, but does not isolate content, diversity or repeated exposure. Against the expanded full run, it changes coverage as well as optimization length. Report these limitations rather than calling it a pure causal estimate.

Commands:

```powershell
python src/run_fixed_updates.py
python src/summarize_fixed_updates.py
```

The runner freezes a plan and trainer hash before launching six runs. It refuses existing plan/run paths to preserve evidence. The summarizer requires all six outputs, matching provenance,30 actual updates,150 actual examples,150 distinct rows and checkpoint reload verification. Real predictions and checkpoints stay private. Public evidence is limited to the plan, code and aggregate summary. Do not report results until all six complete.

## Completed results

All six runs completed and all saved checkpoints passed reload verification. Each processed exactly150 distinct rows in30 optimizer updates.

| GLiClass condition | General macro-F1 | Targeted macro-F1 |
|---|---:|---:|
| Earlier30 rows,30 updates | 0.496 | 0.535 |
| Expanded156 rows,160 updates | 0.478 | 0.468 |
| Expanded pool,30 updates | 0.456 | 0.402 |

Three-seed SD for the capped runs:0.073 general and0.099 targeted. Capping updates did not recover the earlier pilot's mean performance; both arm means were also lower than the expanded160-update runs. This does not support the simple explanation that the added optimization alone caused the expansion decline. It does not rule out other schedules, hyperparameters or content effects. No significance or final-test claim is made.

All per-class metrics, confusion matrices, runtime and source hashes are in `results/fixed30_update_comparison.json`. Preserve this negative ablation rather than choosing its best seed. Prioritize real validation and content diagnosis over another unplanned development parameter search.
