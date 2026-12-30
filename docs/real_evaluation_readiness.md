# Real evaluation readiness — 30 December 2026

The public search has supplied 988 screening candidates and 157 provisional AI labels. These are useful for development and coverage analysis, but are not human-reviewed evaluation gold. Full source details and limitations are in `real_dataset_search.md`.

The separate private human review contains 38 messages: 36 non-urgent, one urgent and one unclear. All remain unassigned and marked `human_reviewed_pending_group_audit`. No final test is locked. The family audit suggests 27 components, not 27 confirmed independent families.

One message has a possible historical-development family link and another has encoding-damage flags. Quarantining both would leave 36 messages (34/1/1); this is a hypothetical count only. Neither labels nor assignments were changed. Do not reconstruct missing text or count automatic grouping as human confirmation.

The main limitation is rare-class evidence. With one urgent example, observed urgent recall can only be 0% or 100%. More synthetic training rows cannot fix that measurement problem. The private inbox sample and the action-enriched public sample also have different selection mechanisms; their class proportions must not be treated as comparable prevalence estimates.

Next steps:

1. Resolve the pending cancellation policy before final annotation and policy freeze.
2. Obtain human decisions on fresh real urgent/unclear candidates, retaining provenance, receipt-time uncertainty and thread/contributor grouping. AI suggestions remain explicitly provisional.
3. Complete group/privacy checks and freeze evaluation IDs and hashes before any new evaluation. Disclose annotation access and possible pretrained-model exposure; do not claim strict blindness.
4. Use only training specifications for matched synthetic expansion. Real evaluation text and paraphrases remain forbidden generation inputs.

Reproduce aggregate checks with `python src/summarize_real_evaluation_readiness.py`. Output: `results/real_evaluation_readiness.json`. The script reads reviewed-source metadata and the existing audit, publishes no message text or individual IDs, and leaves the reserved holdout bodies untouched. No new model evaluation was run for this report.
