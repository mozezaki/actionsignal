# Expanded AI-reference agreement: exploratory protocol

Frozen on 1 January 2027 before predictions on this reference set. This comparison addresses whether the already trained general/targeted systems agree with a larger set of assistant annotations. **It is not an independent human-gold test and does not satisfy the final evaluation gate.**

## Frozen references

Use every retained full-text assistant-labeled row in the current 2,709-message development inventory, except members of groups flagged against the reserved collection. The selection yields **594 messages: 87 urgent, 280 non-urgent and 227 unclear**, across **135 conservative source/family groups**. There are 228 NUS messages and 366 Enron emails. Three assistant-labeled messages in the reserved-linked group are excluded from this comparison, while remaining in the working inventory with their original provenance.

The reference set is enriched by keyword selection, model screening, targeted urgency review and stratified follow-up review. Its class proportions are not natural notification prevalence. The labels are not independently human-verified. English source metadata does not constitute native Hebrew coverage. Historical public messages may occur in model pretraining.

Original timestamps, label origins and approval flags remain unchanged. Only a comparison-group identifier and explicit exploratory purpose are added to the private frozen copy. No reserved body is opened by the preparation or scoring runner. No real message is passed into a synthetic-message generator. Private references and predictions stay off GitHub.

## Fixed systems and controls

- Fit character TF-IDF 3–5-grams plus balanced logistic regression (C=1, max_iter=2,000) on each frozen 1,200-row synthetic arm, seeds 42/123/2026.
- Reuse all six existing GLiClass last-epoch checkpoints from the completed 1,200-per-arm experiment. No retraining, checkpoint selection or threshold tuning. Use 384 tokens, float32 weights, bfloat16 autocast and batch size one.
- Freeze training, reference, grouping and checkpoint hashes before scoring. Freeze the scoring runner in an execution contract before its first new prediction. Its explicit `--allow-ai-reference-agreement` mode keeps the older human-approved evaluation guards unchanged.
- Reproduce each system's historical 36-row control predictions before scoring the expanded references. Fail on a mismatch rather than silently switching implementations.
- Use only receipt, subject and text as features; never reference labels, annotation explanations or source/group identifiers. For GLiClass, constant dummy dataset labels are removed from model inputs.

The plan has twelve runs: two families, two arms and three seeds. Qwen remains in the separate historical comparison; do not imply it was evaluated on these 594 references. The final protocol and its seeds 13/42/73 are unchanged.

## Reporting

Report macro-F1 **agreement with AI references**, agreement accuracy, all class supports and precision/recall/F1, confusion matrices and invalid outputs. Invalid outputs remain errors. Report every seed and mean/sample SD; repeated deterministic TF-IDF fits are not independent replications.

For targeted-minus-general comparisons, use 5,000 paired bootstrap resamples of the 135 conservative groups, seed 42, with the same sampled groups for both arms. Report percentile 95% intervals separately for each training seed. These intervals describe sampling sensitivity conditional on the AI references, not annotation correctness or generalization to real users.

Record batch-one latency after five warm-up rows, excluding model loading and TF-IDF fitting. Report fitting time separately and peak allocated GPU memory. Measure GLiClass inputs before truncation using its actual dataset formatting; report how many exceed 384 tokens. The fixed token limit remains unchanged even if performance suffers. Do not omit long messages after seeing results.

Do not pool these results with the older 36-message scores or attribute the frozen checkpoints to the separate 600-row synthetic extension. Any result-informed improvement is a new exploratory version, not a retroactive change to this plan.

## Commands and status

```powershell
python src/prepare_expanded_ai_agreement.py --inventory data/private/real_scale_pool_v1/followup_002/updated_inventory.jsonl --groups data/private/real_scale_pool_v1/followup_002/group_audit --out data/private/expanded_ai_agreement_v1
python src/run_expanded_ai_agreement.py --model tfidf --run-root runs/private/expanded_ai_agreement_v1 --allow-ai-reference-agreement
python src/run_expanded_ai_agreement.py --model gliclass --run-root runs/private/expanded_ai_agreement_v1 --allow-ai-reference-agreement
```

Existing plans and run directories are never overwritten. Private inputs and local checkpoints are required. [Frozen plan and hashes](../results/expanded_ai_agreement_plan.json). Status at protocol creation: references and checkpoint hashes frozen; no expanded-comparison results claimed.

Execution update: all twelve runs are now complete. The original plan above remains unchanged. [Results and limitations](expanded_ai_agreement_results.md) report the full comparison; the source/truncation diagnostic slices are explicitly identified as additions after initial TF-IDF scores. Public validation: `python src/check_expanded_ai_agreement.py`.
