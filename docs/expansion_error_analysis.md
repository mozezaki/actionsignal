# Where the expanded model lost accuracy

Exploratory comparison on the same36 real development messages:6 urgent,19 non-urgent and11 unclear. Numbers below average GLiClass's three seeds. They are not final-test estimates.

| Arm and training rows | Urgent recall | Non-urgent recall | Unclear recall |
|---|---:|---:|---:|
| General30 | 72.2% | 73.7% | 18.2% |
| General156 | 38.9% | 77.2% | 30.3% |
| Targeted30 | 50.0% | 78.9% | 33.3% |
| Targeted156 | 50.0% | 38.6% | 60.6% |

The two arms have different failure patterns. General-arm expansion reduced urgent detection: correct urgent predictions changed from5/3/5 to1/3/3 across seeds42/123/2026. It improved unclear recall and slightly improved non-urgent recall, but those gains did not offset the urgent-class loss in macro-F1.

Targeted expansion preserved mean urgent recall but sharply reduced non-urgent recall. It predicted unclear16-18 times per run, versus2-14 previously, while only11 development rows have that label. Unclear recall increased, but its mean precision fell from64.3% to38.7%. This is a shift toward unclear predictions, not uniformly improved uncertainty handling. False urgent predictions also rose from2/2/3 to4/4/5.

These are observed error distributions, not a proven cause. Added examples, training updates and content mix changed together. One urgent message changes per-run recall by16.7 percentage points; the same messages repeated across seeds do not create more independent evaluation data. Aggregate counts cannot identify which individual messages changed or establish paired significance.

## Next experiment priorities

1. Audit and human-review the new real candidates; freeze source/template groups before final evaluation. Do not force equal class quotas by changing labels.
2. On validation only, compare fixed training-update budgets to separate longer optimization from the expanded content mix. Define settings before running; keep all runs, including negative ones.
3. Investigate optional/resolved versus missing-context decisions and required-action timing separately. The synthetic diagnostic already shows that expanded GLiClass training failed the49-to-48-hour boundary and missing-receipt checks.
4. Retain extraction-plus-policy as a comparison: its temporal diagnostic was stronger, but its optionality error and real-development invalid outputs remain unresolved. No final superiority claim is justified.

Reproduce with `python src/summarize_expansion_errors.py`. It reads only the two published aggregate result files, verifies matching development hashes and class supports, and writes `results/expansion_error_comparison.json`. It does not read real message bodies.
