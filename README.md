# ActionSignal — Notification Urgency Classification

**Final completion deadline: 9 January 2027.** See the [working checklist](docs/ActionSignal_Final_Checklist.md), [source/model decisions](docs/final_sources_and_models.md), and [pipeline start commands](docs/final_pipeline_start.md).

**30 December progress:** downloaded 10,800 public synthetic notifications and quarantined 8,450 unique English-script candidates (zero approved urgency labels). Prepared 2,400 balanced generation specifications, not generated messages. Selected pinned GLiClass Multilang Mini and Qwen3-4B-Instruct-2507 checkpoints; training is pending. Private real-message review is underway. Historical midterm evidence follows.

Can targeted synthetic training improve urgency classification on real Hebrew and English notifications?

**Midterm status — 20 December 2026:** implemented and trained a linear baseline, ran two local Qwen prompts, reviewed additional real/synthetic messages, and measured three development comparisons. **Targeted training has not shown a consistent advantage. No independent test result exists.**

Labels are **urgent / non_urgent / unclear**. Judge required action and timing at receipt, not the subject. Urgent means required within48h or explicitly now/ASAP. Optional or resolved notices are non-urgent. Missing necessary context is unclear. The project now covers payment, appointment, delivery and administrative notices; it no longer predicts nine finance categories.

## Start here

- [Public presentation PDF](presentation/Public_Midterm.pdf) · [editable PPTX](presentation/Public_Midterm.pptx)
- [15-minute preparation checklist](docs/presentation_checklist.md)
- [Measured results](results/README.md) · [machine-readable metrics](results/summary.json)
- [Experiment and completion plan](docs/experiment.md)
- [Label policy](docs/label_policy.md) · [three-paper comparison](docs/related_work.md)
- [Data and provenance](data/README.md) · [running the code](docs/reproduction.md)

## Current evidence

| Material | Count | Status |
|---|---:|---|
| Original synthetic arms | 90 + 90 | AI-reviewed; later human sample18 |
| New realistic synthetic arms | 15 + 15 | All30 reviewed and policy-adjudicated |
| Real development | 15 + 21 = 36 | Reviewed, already seen, six urgent examples total |
| Reserved real candidates | 9 | Not evaluated; labels/split still to validate |

Original15: general90 macro-F1 **.555**, targeted90 **.302**. Additional21: **.411 vs .324**; revised Qwen **.400**. Combined36 with new reviewed15/arm: **.432 vs .344**. These are separate experiments, not interchangeable headline scores.

![Class distribution and text lengths](figures/data_eda.png)

Class imbalance, short synthetic text, missing original receipt times and unclear-label errors explain why this remains exploratory. Real messages and raw model logs are private. Only synthetic data and aggregate evidence are published; the public slides omit private excerpts.

## Quick integrity check

```bash
python -m unittest discover -s tests -v
python src/check_public_artifacts.py
```

For training and optional Ollama evaluation, follow [reproduction instructions](docs/reproduction.md). Private evaluation text is not distributed, so exact external reproduction of the private scores is limited.

## Next milestone

Validate and lock a new unseen evaluation set, finish synthetic review, compare equal-size arms, train/fine-tune the chosen final classifier, and evaluate once. Working dates and fallbacks are in the experiment plan. The midterm package is frozen for rehearsal.

Obsolete nine-class prototype files, Indian/public SMS import artifacts, old notebooks and stale plans were removed from the current tree. Earlier work remains in Git history. See [changelog](CHANGELOG.md).
