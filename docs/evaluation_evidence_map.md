# What each evaluation can establish

The project has several different evidence sets. Their scores must not be combined or described as one final test.

| Evidence | Reference and exposure | Useful conclusion | Limit |
|---|---|---|---|
| Historical 36-message comparison | Reused development labels; 35 families | Track earlier experiments and reproduce control predictions | Repeatedly consulted; too small for final performance claims |
| Expanded 594-message comparison | Full-text assistant labels; 135 conservative groups; historical English | Compare fixed systems on a larger, common real-source reference set | AI-reference agreement, selection bias and possible pretraining exposure; not independent human gold |
| Synthetic temporal diagnostic | 24 authored cases, four scenario families | Check specific deadline, optional-action and missing-context behavior | Artificial and small; not natural-message accuracy |
| Current 2,698-message real inventory | 706 assistant-reviewed labels, 1,992 local-model suggestions | Source coverage, annotation workload and candidate development data | An inventory count is not an evaluation sample size; snapshots overlap; the 594-reference comparison remains frozen before the latest review |
| Reserved public and private candidates | 60 public and nine private candidates kept semantically unread by the assistant | Potential inputs for a later locked evaluation | Not approved test data; one public candidate has an overlap hold; labels, coverage and groups remain unresolved |
| Proposed simulated receipt contexts | Real parent wording with explicitly hypothetical timing | A future controlled augmentation or timing-consistency experiment | Not recovered receipt metadata, new real notifications or natural test cases; not executed |

## Comparison rules

- Report class support, every planned seed, invalid outputs and source coverage with the score.
- Keep a parent message and its template/source relatives in the same split. Any simulated contexts or translations inherit the parent's split and exposure history.
- Keep unknown receipt times unknown. Classify without them only when the message supplies enough action/timing evidence.
- Keep invalid outputs in the denominator. Do not repair them after observing the reference label.
- Report paired group-bootstrap intervals as conditional on the current reference labels. They do not correct annotation bias or make a development set independent.
- Preserve historical results after policy or data changes. A new policy requires a named version and a separate comparison.

The final evaluation gate remains open. The next useful improvement is trustworthy labels and native Hebrew coverage, not a larger count of repetitive generated messages. A negative result on the controlled synthetic comparison is still a result and must remain visible.

See the [594-message trained-model comparison](expanded_ai_agreement_results.md), [completed four-variant Qwen comparison](qwen_expanded_agreement_results.md), [Qwen extension protocol](qwen_expanded_agreement_protocol.md), [group audit](real_split_group_audit_20270101.md), and [final checklist](ActionSignal_Final_Checklist.md).
