# Final evaluation protocol — pending data lock

Originally written 30 December 2026 after development experiments, before any approved final-test evaluation. Amended 1 January 2027 after the 594-reference Qwen comparison and whitespace audit, before receipt of the new reserved-review decisions. This is a prospective final-evaluation plan, not a claim that the existing development analyses were preregistered. No final dataset or model lock is complete yet.

## Data gates

Target1,200 accepted new synthetic rows per arm, with matched class/language/domain distributions and documented method strata. Count unique accepted rows, not specifications or copied bundles. If the target is missed, record the actual shortfall and freeze the largest equally sized approved arms before evaluation; do not select a training size using test results.

Real labels must be human-supplied, with privacy/scope checks and confirmed family assignments. AI suggestions remain distinct. Group duplicate messages, sender templates and linked threads before assigning validation/test. Exclude historical development rows and their linked families from the independent final test. Explicitly audit the existing reserved candidates; an unflagged automatic similarity check is insufficient proof of independence. Do not use any held-out body or translation for generation.

Target50 validation and100 test rows, with at least25 test examples per class if collection permits. These are collection goals, not reasons to force labels. Record class/language/domain counts, selection procedure and missing receipt evidence. If review or coverage falls short, publish a smaller exploratory evaluation with the limitation clearly stated; do not claim that the target or independent-test gate passed. Resolve cancellation policy before final labeling. Unverified receipt claims must not silently become verified model inputs.

## Fixed comparisons

| System | Training/prompt conditions | Seeds |
|---|---|---|
| Character TF-IDF + logistic regression | Matched general and targeted arms; existing3–5gram/C=1/balanced configuration |13,42,73 |
| Full-weight GLiClass multilingual mini | Same two arms; pinned revision; limited validation selection below |13,42,73 |
| Qwen3-4B-Instruct-2507 | Frozen zero-shot and fixed three-shot prompts | Deterministic greedy inference |
| Qwen extraction + deterministic policy | Same input fields; frozen extraction prompt/parser/policy | Deterministic greedy inference |
| Qwen extraction + whitespace-tolerant evidence parser | Same saved extraction output; whitespace-only parser fixed by the 1 January amendment | No additional model generation |
| Qwen3.5-4B zero-shot | Same frozen direct prompt and pinned newer revision | Deterministic greedy inference |

The Qwen rows are instruction-model conditions, not additional independent model families. Keep the baseline, trained classifier and instruction model as three distinct families. Use revisions already recorded in config/final_models.json; any change requires a documented pre-test amendment and new lock. Qwen3.5 has now completed a classifier comparison on AI references, separately from its rejected generation trial. Its screening role and historical-public-source exposure remain limitations.

The whitespace condition was chosen after development error inspection. Preserve the strict condition alongside it; never replace the original development score. A future locked evaluation can assess both prospectively, but the existing replay is post-hoc. No final-test outcome was used to choose this amendment.

For GLiClass, keep learning rate1e-5, weight decay0.01, microbatch1, accumulation5 and maximum384 tokens. Compare only3 versus5 epochs on the new validation set, training seed42, both arms. Select one shared epoch count by the mean of the two arms' validation macro-F1; choose3 epochs on an exact tie. Retrain both arms at that shared setting for final seeds13/42/73. Keep all validation outcomes. No learning-rate sweep or best-seed selection. These final seeds preserve the original checklist plan; earlier development seeds42/123/2026 remain separate.

Three-shot examples must come only from approved training material, one per class. Freeze exact IDs, text hashes and their order before final scoring; do not choose them using test examples. Freeze all prompt and parser code hashes. Receipt masking may be scored as a predeclared sensitivity condition on the same frozen checkpoints, with original gold labels unchanged; it is not a new independent test.

### Predeclared small-data fallback

The 50-validation/100-test targets may be infeasible. If fewer than 150 eligible human-reviewed messages survive the policy/privacy/family audits, or a group-disjoint 50/100 partition cannot be formed, skip validation-based epoch selection. Use the already documented five-epoch GLiClass configuration for both arms and all final seeds, without using held-out predictions to choose settings. Record the exact shortfall and use the eligible reviewed sample only for a separately labeled exploratory human-reviewed evaluation. Do not claim the original independent final-test gate or sample targets passed. Unknown receipt times may remain unknown; simulated contexts and AI reference labels cannot fill this evaluation shortfall.

## Scoring and uncertainty

Primary metric: fixed three-class macro-F1. Report all class supports, precision/recall/F1, confusion matrices, urgent misses and false alarms, invalid outputs, and verified language/domain slices with their denominators. Invalid/malformed predictions are failures, never dropped or silently relabeled unclear. Retain absent classes in macro-F1 with zero contribution when appropriate; call tiny or missing-class slices descriptive only.

Report mean and sample SD across the three training seeds, and every seed's result. Do not count repeated predictions on the same messages as extra independent examples. For paired system comparisons, use5,000 family resamples with replacement, bootstrap seed42, identical sampled families for both systems, and95% percentile intervals. Report intervals separately per training seed; seed SD and family-sampling intervals answer different questions. No multiplicity-adjusted significance or equivalence claim is planned.

Measure batch1 latency and peak allocated GPU memory on the same hardware, recording precision, prompt/output limits, warm-up handling and whether loading is excluded. Report extraction/policy latency separately from direct prompting. Keep existing24-row synthetic temporal diagnostics explicitly separate from natural-real test scores; they were designed after development failures and are not blind confirmation.

## Lock and execution

Before accessing final test predictions, write a manifest containing: policy version/hash; train/validation/test hashes and row counts; human review and family-audit references; receipt verification handling; model revisions; environment/hardware; chosen hyperparameters and validation-selection record; prompt/exemplar/parser hashes; seeds; metrics and planned comparisons. No placeholder hashes count as a completed lock.

Run all locked systems and seeds as one scheduled evaluation batch. After scoring, analyze errors without changing the evaluated system. Any test-informed fix belongs to a new exploratory version and requires genuinely new test data for an independent claim. A deterministic rerun of identical artifacts may check reproducibility but does not create new evidence.

Use `python src/check_final_evaluation_lock.py --manifest <private-lock.json>` as a mandatory preflight before final scoring. It checks recorded review/audit gates, actual artifact hashes, human-label provenance, privacy/scope approvals, real content, observed-or-unknown timing, group/row separation and overlap holds. The validator does not authenticate reviewers or establish semantic independence itself; the referenced audits must actually be completed. The current `config/final_evaluation_pending.json` intentionally fails this check and executes no models. The [lock contract guide](final_lock_contract.md) documents the required fields.

As of 1 January, the 2,400-row training target and its development comparison are complete. Remaining final-evaluation gates are independent label review, receipt/family verification, cancellation policy and a locked split. Assistant-reviewed real candidates remain explicitly AI-labeled; they can support exploratory analysis but do not satisfy the independent human-gold gate. Present any unmet gates honestly if the deadline arrives before they are resolved.

The [current split-group audit](real_split_group_audit_20270101.md) joins 2,709 development rows into 268 conservative groups. It flags one of the 60 reserved candidates through an automated textual link and holds the 14 development messages in the linked group. A future lock must consume the private reserved-hold sidecar and the connected source/family assignments; the remaining 59 public candidates are unflagged, not approved. Original reservations and their unread status remain preserved. This audit adds a safeguard, not a final split or an evaluation result.

After follow-up 003, the unchanged-context subset contains 2,698 rows in 267 inherited conservative groups. All 14 overlap-held development rows remain held. The [inheritance report](../results/real_inherited_groups_followup003.json) preserves the previous grouping and reservation constraints; it is not a new independence audit. The frozen 594-reference development comparison is separate from this final protocol.
