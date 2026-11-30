# Experiment v1: targeted event contrasts
Question: at equal class counts and training size, do targeted event contrasts reduce renewal/price-change and failed/resolved-payment confusions versus generic synthetic messages?

## Planned arms
A: 90 generic messages, 10 per class, for the first API pilot.
B: 90 messages with identical class counts and attribute schedule; 40 belong to two targeted contrast pairs, the remaining 50 cover the other labels.
Generate an additional 27 validation messages per arm in separate scenario groups. For the scientific comparison, select one common, independently reviewed validation set before tuning; do not select each arm using its own easier validation set.
Each round contains all nine labels. Keep every round, paired variant and paraphrase in one split. The same source scenario must have the same split across arms. Prefixes in record IDs are never classifier inputs.

## Fair comparison
Use the same generator ID, prompt version, temperature, attribute schedule, training size, class counts and classifier settings. Record token usage and actual costs if available. Use three seeds after the pilot; report mean and spread. Log all exclusions. Replace rejected examples within the same label/attribute cell, not by changing the class balance.
Control quantity first; the original 450–4500 size sweep is secondary and postponed.

## Evaluation
Do not call synthetic validation "real-world performance".
First establish a gap using development examples and a generic baseline. Candidate challenges are hypotheses until measured.
Create a separate, locked real-message test set (original proposal target: 270, 30/class; collection feasibility unknown), with 90 separate real development examples. If infeasible, revise scope before testing.
Never show test messages to a generator or choose training prompts based on test errors. Provider-published examples are a distinct source slice, not delivered inbox messages.
Primary: nine-class macro-F1. Secondary: per-class precision/recall, confusion counts, two-class confusion rates for the planned pairs, and response latency. Report support counts.
Use a separately authored, manually verified contrast challenge set for both-correct pair accuracy, with source groups absent from training. Label it synthetic.
A useful outcome would be a reduction in planned pair confusions without a broad macro-F1 decline; thresholds and minimum sample size must be set before final testing.
A null or negative effect is valid. Do not claim invention of counterfactual augmentation or proven domain novelty.

## Privacy and provenance
Use only consented, locally redacted messages or public material with suitable reuse permission. Do not export a private inbox or send it to the generator. Track original source/template groups and permission basis. Synthetic samples can use fictional facts.

