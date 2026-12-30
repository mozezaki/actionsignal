# Uncertainty around synthetic expansion

We resampled the35 existing provisional message families from the36-row historical development set5,000 times with replacement. Within each draw, each compared model received exactly the same sampled rows. Training seeds were kept separate. All nine descriptive95% percentile intervals include zero.

| Difference in macro-F1 | Training seed | Observed |95% family-bootstrap interval |
|---|---:|---:|---|
| Expanded minus pilot, general |42|-0.061|[-0.244,0.127]|
| Expanded minus pilot, general |123|-0.013|[-0.203,0.179]|
| Expanded minus pilot, general |2026|+0.018|[-0.172,0.202]|
| Expanded minus pilot, targeted |42|-0.041|[-0.215,0.154]|
| Expanded minus pilot, targeted |123|-0.066|[-0.281,0.141]|
| Expanded minus pilot, targeted |2026|-0.094|[-0.230,0.041]|
| Expanded targeted minus general |42|+0.063|[-0.126,0.263]|
| Expanded targeted minus general |123|+0.008|[-0.201,0.216]|
| Expanded targeted minus general |2026|-0.101|[-0.281,0.080]|

The observed expanded means are lower, but this sample does not establish a reliable population-level decrease or a winning arm. Intervals spanning zero are not proof of equivalence or no effect. Do not turn the negative observed result into a claim that more synthetic data inherently harms performance.

These intervals condition on fixed model predictions and provisional grouping; they do not account for all model-development choices or training-seed variability. The same development set has been reused, comparisons are posthoc, and no adjustment for nine comparisons was made. Thus these are descriptive sensitivity summaries, not confirmatory significance tests. Four draws lacked at least one class; macro-F1 always retained all three labels, with absent/unpredicted classes contributing zero.

No new model inference was run and no held-out text was read. `python src/bootstrap_expansion_comparisons.py` reproduces `results/expansion_family_bootstrap.json` when the private development file and fixed prediction sets are available. The public report contains aggregates and hashes only.
