# Absolute-deadline expansion batch

Added60 assistant-authored and self-reviewed training messages under specification IDs160–169 in each arm. Each arm adds30 rows:10/class,15 Hebrew,15 English and6/domain. Unlike the preceding completion-status batch, both urgent and non-urgent examples here require action. Explicit deadlines are24h or144h after the frozen synthetic receipt time; unclear examples request action/contact without an action deadline.

The10 targeted urgent/non-urgent pairs have identical subject and message wording apart from the deadline date. General rows use separate situations. This makes deadline distance necessary for these labels, rather than allowing all non-urgent rows to be recognized from no-action wording. The examples are training material, not the still-outstanding independent temporal diagnostic benchmark.

Dates are deterministically inserted into separately authored messages. No API generation call, exact assistant revision or random sampling seed is claimed. Source drafts, explicit review decisions, derived deadline metadata and final rows are preserved. All60 labels agree with the existing policy engine when supplied the authored action/deadline facts; this checks arithmetic and consistency, not independent semantic annotation.

Checks passed for language, length, literal evidence, matching arm distributions, unique IDs and exact bodies against all earlier132 rows. No cross-family character5gram Dice>=0.85 matches were flagged. All10 targeted date-only pairs normalize to matching wording after variable masking. Training/development guards pass. Related semantic scenarios can still recur; similarity checks do not prove independence.

Current accepted new total:192 (96/arm), leaving2208 toward2400. Each arm has32/class and48/language. Cumulative domain counts are21 payments,21 appointments and18 each of the other three domains. No new model runs were performed on the expanded inventory; the latest model pilot still uses30/arm. The presentation draft remains a frozen earlier snapshot.

Limitations: assistant self-review is non-blind; no human approvals; explicit times all use10:00 and only24h/144h offsets. Later expansion must add boundary cases, varied clocks, durations, missing/contradictory timing and optionality without counting paraphrases as independent situations.

Reproduce with `python src/author_deadline_batch3.py` into a fresh output directory, then `python src/audit_new_synthetic_inventory.py`. Data: `data/synthetic/assistant_deadline_batch3_v1/`. Aggregates/hashes: `results/assistant_deadline_batch3_review.json` and `results/new_synthetic_inventory.json`. No real or reserved evaluation text is loaded by this authoring script.
