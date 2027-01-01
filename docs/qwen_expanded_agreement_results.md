# Qwen agreement on 594 real-source messages

All four planned local Qwen variants completed on the same 594 assistant-labeled development messages and 135 groups. These are AI-reference agreement results, not independent human-gold accuracy. No real-body generation, annotation relabeling or final-test approval occurred.

| Variant | Macro-F1 agreement | Urgent recall | Invalid | Seconds/message |
|---|---:|---:|---:|---:|
| qwen3_zero | 0.521 | 0.828 | 0 | 0.353 |
| qwen3_three | 0.625 | 0.667 | 0 | 0.437 |
| qwen3_extract | 0.602 | 0.540 | 126 | 2.601 |
| qwen35_zero | 0.627 | 0.644 | 0 | 0.506 |

All three Qwen3 historical control-label sets reproduced. Qwen3.5 has no corresponding historical control. Its source-screening role creates a possible annotation-family bias; its agreement must not be treated as independently verified correctness. The three-shot condition retains its historical Hebrew examples even though the expanded references are English.

## Paired group-bootstrap comparisons

5,000 resamples, seed 42; 95% percentile intervals. All six GLiClass seeds/arms are compared, without choosing a best seed. Intervals condition on AI references and are descriptive, without multiplicity correction.

| Comparison | Difference | Interval |
|---|---:|---|
| qwen3_three minus qwen3_zero | +0.104 | [+0.055, +0.149] |
| qwen3_extract minus qwen3_three | -0.023 | [-0.077, +0.034] |
| qwen35_zero minus qwen3_zero | +0.106 | [+0.063, +0.146] |
| qwen3_three minus gliclass_general_seed42 | +0.281 | [+0.227, +0.331] |
| qwen3_three minus gliclass_general_seed123 | +0.241 | [+0.189, +0.290] |
| qwen3_three minus gliclass_general_seed2026 | +0.318 | [+0.253, +0.379] |
| qwen3_three minus gliclass_targeted_seed42 | +0.282 | [+0.218, +0.348] |
| qwen3_three minus gliclass_targeted_seed123 | +0.274 | [+0.217, +0.327] |
| qwen3_three minus gliclass_targeted_seed2026 | +0.239 | [+0.189, +0.285] |

## Limits and reproduction

There is no input truncation in these Qwen runs. Direct outputs are capped at 64 tokens; extraction at 320. Invalid structured outputs and unsupported evidence remain errors. Parsing validates literal evidence but not semantic extraction correctness. Source slices, token counts, peak GPU allocation and structural-error counts are in the aggregate report; raw text, responses and facts remain private.

Qwen3.5 logged reference PyTorch fallbacks for causal_conv1d and gated-delta kernels. Latencies reflect this local configuration, not optimized architecture-level speed comparisons. Generation timing excludes model loading and input tokenization; these are single-machine observations, not deployment benchmarks.

The amendment was frozen after the TF-IDF/GLiClass results, before Qwen scoring. It does not retroactively preregister earlier analyses. Historical public messages may occur in pretraining, and all selected references were development-exposed. The separate 600 synthetic candidates were not training material for these systems.

[Frozen protocol](qwen_expanded_agreement_protocol.md) · [Plan](../results/qwen_expanded_agreement_plan.json) · [Full results](../results/qwen_expanded_agreement_results.json)

`python src/summarize_qwen_expanded_agreement.py --run-root runs/private/qwen_expanded_agreement_v1 --baseline-root runs/private/expanded_ai_agreement_v1`
