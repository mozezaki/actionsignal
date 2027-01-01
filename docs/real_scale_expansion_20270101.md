# Real-data expansion and separate synthetic extension

Updated 1 January 2027. This report supersedes the first 60-case desktop review as the current expansion status. It does not replace frozen experiments or certify an independent final test.

**Latest working inventory: 2,698 messages, 90 urgent / 1,563 non-urgent / 1,045 unclear.** There are 706 retained assistant-reviewed labels and 1,992 model suggestions. The sections below preserve earlier snapshots; see follow-up 003 at the end for the latest changes. The figure and initial table describe the frozen first expansion, not today's count.

![Provisional real message counts and source coverage](../visuals/real_scale_inventory.svg)

## What was completed

| Material | Count | Interpretation |
|---|---:|---|
| New real-source annotation pool | 3,000 | 1,500 NUS SMS and 1,500 Enron emails; historical, enriched selection |
| Provisional real representatives after quality/family filters | 2,565 | AI annotations, private development inventory |
| Model-suggested labels within representatives | 2,352 | No claim of individual assistant or human validation |
| Assistant full-text labels within representatives | 213 | Identified separately per row |
| Separate Enron shortlist | 266 fully read | 255 labels, 10 exclusions, one hold; four additional family-screen exclusions |
| Full-text quality sample within the new pool | 120 | 60 SMS and 60 emails; frozen assistant decisions before viewing model predictions |
| Separate targeted full-text review within the new pool | 88 | 27 urgent labels; current-immediacy keyword enrichment, not an accuracy sample |
| Additional model-urgent suggestions checked in full | 21 | 12 retained as urgent; remaining cases corrected or held |
| Frozen synthetic experimental inventory | 2,400 | 1,200 per arm; previous training and scores unchanged |
| Separate synthetic extension | 600 | 300 Hebrew, 300 English; 200 per class; 50 authored scenario families |

The 2,000-real-example count target is met for provisional real development representatives. It is **not** a target of 2,000 independently verified labels. New synthetic inventory plus the extension totals 3,000; the historical 210 remain separate. Do not add overlapping collections or count frozen copies again.

Provisional real label counts: **42 urgent, 1502 non-urgent, 1021 unclear**. There are zero newly human-approved labels, zero new training rows, and zero final-test rows. These are genuine source messages, but their labels and privacy review remain provisional.

## Annotation quality

The local annotator was `Qwen/Qwen3.5-4B` at revision `851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a`, with thinking disabled, greedy decoding, full supplied text and no invented receipt timestamps. The first 1,512 rows used batch size 8; memory pressure on longer emails prompted a 32-row batch-size-2 check, then a continuation at batch size 4. All inference contracts and the exact ordered merge are recorded. The older Qwen3 pilot had schema and semantic failures. Qwen3.5 fixed some cases but still confused confirmations with requests, mixed-language SMS, cancellation holds and urgency. Its output was therefore retained as suggestions, not promoted automatically to gold data.

The full-text assistant sample excludes the 40 pilot cases. On 115 cases both reviewers kept, labels agreed in 88 cases (76.5%). Inclusion decisions agreed in 115/120 cases. There were 32 cases with a label or inclusion disagreement. These are **two-AI annotation agreement figures, not classifier accuracy or inter-human agreement**. The assistant sample contains only three urgent cases, so it cannot establish urgent-class reliability. All 120 assistant decisions are preserved; they override model suggestions only for those explicitly reviewed cases.

An additional 88-message targeted review produced 27 urgent, 31 non-urgent and 25 unclear labels, with 5 privacy exclusions. It is disjoint from the quality sample and pilot. These decisions also override suggestions only for the explicitly reviewed records. Keyword enrichment and repeated corporate templates mean its urgent proportion is not a prevalence estimate.

A further 21 model-urgent suggestions outside those two reviews were read in full. Only 12 retained the urgent label; five became unclear, three non-urgent, and one a policy hold. This targeted correction pass is not an accuracy estimate. Across the three explicit review sets, 229 messages have recorded assistant decisions; 213 survive the representative export. All 42 urgent labels in that export have full-text assistant review. The remaining 2,352 labels are local-model suggestions, so the volume milestone must not be presented as a completed high-quality benchmark.

## Deduplication, exposure and privacy

The 3,000-row pool contains 2977 numeric-masked unique bodies and 2813 character-similarity components at cosine threshold 0.90. 247 rows belong to repeated components. The provisional inventory keeps one representative per eligible detected component. This is an approximate family screen, not proof of semantic independence.

Automatic comparison with the reserved 60 candidates flagged 64 rows after component propagation. Those components are excluded from the provisional representative export. Reserved texts were not displayed for semantic review. The private nine remain unread. Source contributor/mailbox and similarity-family grouping must both constrain any future split; the existing reserved collection is not automatically certified as a final test.

All model-processed messages are recorded as development exposure. Full-text assistant reading is tracked separately. Automatic redaction leaves residual identifiers: source bodies, CSV exports, per-message predictions and review decisions remain private. Source release/license attribution still needs verification before redistribution. No real or reserved message was used as synthetic generation input.

The [publisher release and removal-list checks](real_source_provenance_20270101.md) found no listed withdrawn Enron paths in the user's CSV or selected pools. That path-only check does not establish release equivalence or redistribution permission.

## Synthetic method and limitations

The extension uses 50 independently authored bilingual task definitions and six deterministic conditions: immediate action, a 24-hour deadline, a 96-hour deadline, resolved action, missing receipt time, and missing deadline. It contains 600 distinct rendered bodies, not 600 independent scenarios. Both languages and all variants of a family must stay together in any split. Regular wording can make synthetic evaluation easy; this extension is not evidence of natural-language robustness or a new model-performance result.

The extension stays outside the frozen general/targeted arms. It is not a matched-arm experiment. A future training experiment needs an explicit new protocol; old scores cannot be attributed to these 600 candidates.

The [cross-inventory audit](../results/synthetic_extension_overlap_audit.json) found no exact duplicate bodies or character-similarity pairs at 0.90 between the extension and frozen synthetic arms. This is a textual-overlap check, not proof of semantic diversity. Clean-directory regeneration reproduced the extension bytes exactly.

## Reproduction

Public checks and fictional extension, without private messages:

```bash
python -m unittest discover -s tests
python src/build_synthetic_extension_600.py
```

The extension refuses to overwrite an existing output directory. Its renderer reads no real messages. Private-source procedures are `prepare_real_scale_pool.py`, `label_real_scale_pool.py`, `audit_real_scale_labels.py`, `audit_real_scale_families.py`, `record_real_scale_quality_review.py`, and `finalize_real_scale_inventory.py`; each takes explicit private inputs and records provenance. Source files and AI reference annotations are not redistributed, so private annotation results cannot be reproduced from this public repository alone.

Evidence: [selection](../results/real_scale_pool_selection.json), [model screening](../results/real_scale_label_screen.json), [annotation agreement](../results/real_scale_annotation_quality.json), [family audit](../results/real_scale_family_audit.json), [provisional inventory](../results/real_scale_provisional_inventory.json), [completed shortlist](../results/desktop_enron_completed_review_20270101.json), and [synthetic extension](../results/synthetic_extension_600.json).

## Remaining work

### Follow-up review 001 (1 January 2027)

The frozen export above remains unchanged. A separate working inventory now contains **2,553 real messages: 43 urgent, 1,495 non-urgent and 1,015 unclear**. Its [aggregate evidence](../results/real_inventory_review_followup_001.json) records the input and output hashes.

This pass read 120 complete supplied messages, selected deterministically as 30 per source/model-label stratum (NUS/Enron and unclear/non-urgent). Model reasons were hidden during reading; the selection strata were known. It corrected 29 retained labels, excluded 11 privacy/content cases and held one cancellation case. One previously non-urgent message was urgent because the sender was already waiting and requested the recipient's location. Fifteen unclear labels became non-urgent, while thirteen non-urgent labels became unclear.

The working inventory has **321 retained assistant-reviewed labels and 2,232 local-model suggestions**. All 43 urgent labels have assistant full-text review. These are AI decisions, not independent human gold. This selected follow-up is not a representative accuracy estimate. Previous Library exports and experiment inputs still describe the frozen 2,565-row version; do not silently mix versions.

Urgent examples remain only 1.7% of this working inventory. Prioritize a separate, provenance-preserving search for explicit required-action messages rather than expanding routine conversation. A planning target of 200–300 real urgent examples is aspirational, not a labeling quota or a professor requirement. Keep original deadlines and receipt limitations; do not relabel ambiguous messages to meet it.

- Resolve annotation disagreements and cancellation policy; audit more genuine urgent messages and Hebrew coverage.
- Complete privacy, licensing, receipt-time and source/family audits.
- Obtain independent review where feasible; otherwise disclose AI labels and their measured disagreement.
- Lock a final split and protocol before final scoring. Do not report annotation agreement as model performance.

## Immediate-action source expansion and working v2

A new scan searched the complete 55,835-row NUS source and the 517,401-row downloaded Enron CSV, applying the prior Enron eligibility dispositions. Immediate/action wording produced 3,619 candidates before source caps and further screening. The scan excluded previously selected exact bodies and reserved contributors/mailboxes. Of 216 capped candidates, 23 were deferred by approximate character similarity to earlier/reserved bodies or preceding candidates, leaving **193 new candidates (16 NUS, 177 Enron)**. No urgency label was assigned by this scan. [Selection evidence](../results/immediate_action_candidate_selection.json).

All 193 candidates' source groups occur in the existing 3,000-row development pool or completed Enron shortlist (metadata-only group comparison: zero new groups). They are therefore development expansion, not a new group-independent test. Quoted-history parsing is heuristic: manual reading found missed thread boundaries, boilerplate disclaimer matches, optional offers and completed actions. Keyword selection is not a labeler.

The first **60 full-text reviews** covered all 16 SMS candidates and 44 emails with source-group diversity. They retained **16 urgent, 18 non-urgent and 12 unclear** cases, excluded 13 privacy/content cases, and held one attendance refusal under the unresolved cancellation policy. **133 candidates remain unread by the assistant.** Exclusions for residual contacts or tracking identifiers may be repairable; they are retained privately for later redaction, not silently deleted. [Review evidence](../results/real_candidate_review_immediate_001.json).

Appending the 46 retained cases to the prior 2,553-row working inventory yields **working v2: 2,599 messages, with 59 urgent, 1,513 non-urgent and 1,027 unclear**. There are 367 retained assistant-reviewed labels and 2,232 local-model suggestions. All 59 urgent cases have assistant full-text review. Exact normalized bodies and IDs were checked again at merge. No new training or final-test rows have been approved, and the frozen v1 Library exports remain unchanged. [Working inventory evidence](../results/real_working_inventory_v2.json).

The [simulated receipt-context protocol](simulated_receipt_context_protocol.md) documents the separate proposed experiment. Missing timestamps are not grounds for pretending messages were received on invented dates. Real text with simulated timing must be identified as mixed real/synthetic-context augmentation, not additional verified real notifications.

## Completed immediate-action review and working v3

The second batch completed full-text review of all remaining **133 emails**. It retained **24 urgent, 45 non-urgent and 35 unclear** cases; 28 were excluded for privacy, missing content or repeated template, and one attendance refusal was held. There are **zero unreviewed candidates left in this 193-row expansion**. Across both batches, 150 were retained (40 urgent, 63 non-urgent, 47 unclear), 41 excluded and two held. [Second-batch evidence](../results/real_candidate_review_immediate_002.json).

**Working v3 contains 2,703 messages: 83 urgent, 1,558 non-urgent and 1,062 unclear.** Of these, 471 retained labels have assistant full-text review and 2,232 remain local-model suggestions. Every urgent label has assistant review, but none is independent human gold. The inventory contains 1,395 NUS messages and 1,308 Enron emails. This remains an English-dominated historical development collection with inadequate native Hebrew and contemporary notification coverage. [Working v3 evidence](../results/real_working_inventory_v3.json).

The merge checked exact normalized bodies and IDs again. A repeated performance-review notification was explicitly excluded despite passing approximate similarity screening, illustrating that numerical deduplication alone misses templates. Related newsletter series and source groups must stay together in any future split; textual uniqueness does not mean independent scenarios.

No receipt timestamps were invented. New urgent labels concern explicit recipient action, such as an immediate account restriction, ASAP operational correction, or required review to unblock a pending transaction. Optional offers, completed replies, standing policies and disclaimer instructions were not made urgent merely because they contain immediate-action words. Identifiable private health, estate, personnel or contact details were retained only in the private exclusion records pending repair or final exclusion.

Frozen v1, earlier working versions, Library exports and model experiment inputs remain unchanged. The public repository provides aggregate lineage checks through `python src/check_working_real_progress.py`; private bodies and per-message annotation decisions are not published.

## Contact repairs and working v4

Twenty-one previously excluded messages were selected for targeted redaction of contact details, credentials, account/order/tracking identifiers or postal addresses. The original copies and exclusion decisions remain frozen. The complete transformed text was then read again: **19 recovered messages (3 urgent, 9 non-urgent, 7 unclear), one continued privacy exclusion and one policy hold**. These are recovered source messages, not 21 additional independent source observations. One wrapped account identifier survived the automated repair and was caught in full-text review. [Repair review](../results/real_candidate_review_contact_repair_001.json), [redaction plan](../results/real_contact_repair_selection.json).

**Working v4 contains 2,722 real messages: 86 urgent, 1,567 non-urgent and 1,069 unclear.** There are 490 retained assistant-reviewed labels and 2,232 model suggestions. All urgent labels remain assistant-reviewed, not independent human gold. Of the 193 immediate-action source candidates, 169 are now retained after repair; three are policy holds and 21 remain excluded. None has a fabricated receipt time or new training/final-test approval. [Working v4 evidence](../results/real_working_inventory_v4.json).

The [post-repair overlap audit](../results/real_contact_repair_overlap.json) compares repaired additions with each other, the 2,703-row base and the protected 60-candidate reference automatically, without displaying reserved text. No character-similarity pair reached 0.90. This does not certify semantic independence or complete privacy clearance; names and other residual details can remain in private records.

The saved private HTML review page and CSV were replaced with working v4 while retaining their existing Library identities. The page can reuse explicit browser decisions for 2,553 unchanged subject/text pairs from frozen v1, when prior storage is accessible in the same browser origin. It does not migrate a decision onto changed text, delete old browser storage, or turn an AI suggestion into a human decision. CSV human-review fields remain blank until explicit user review. Browser-origin/storage restrictions can prevent automatic carry-over; keep prior exported decisions backups.

This delivery refresh does not alter frozen source inventories, prior model inputs or any reported experiment score. Source licensing, privacy, native Hebrew coverage, urgent support and an independent final evaluation remain open gates.

## Follow-up review 002: preserved working snapshot

A second deterministic 120-case follow-up reviewed another 30 messages per source/model-label stratum. Each complete supplied text was read with model labels and explanations omitted from the reading output; the selection strata were known. Previously assistant-reviewed messages were ineligible. This is a stratified annotation pass, not a representative accuracy estimate or independent human evaluation.

The pass retained **107 messages: 2 urgent, 59 non-urgent and 46 unclear**. It corrected 24 retained labels: 15 unclear to non-urgent, two unclear to urgent, and seven non-urgent to unclear. Ten messages were excluded for residual contact/address information or unsuitable sensitive personal content; three attendance/cancellation cases remain policy holds. The two new urgent decisions follow explicit requests to hurry or act as quickly as possible. Neither relies on an invented receipt date. [Aggregate evidence](../results/real_inventory_review_followup_002.json).

The current working inventory contains **2,709 real messages: 88 urgent, 1,566 non-urgent and 1,055 unclear**. It includes 1,391 NUS messages and 1,318 Enron emails, with **597 full-text assistant labels and 2,112 local-model suggestions**. All urgent labels have assistant review; none is independent human gold. The decrease from v4 is intentional: 13 unsuitable or unresolved records were deferred, not replaced to maintain a count. Earlier copies and all reported model scores are preserved.

Observed annotation pitfalls include treating quoted requests as current tasks, confusing the sender's own obligation with the recipient's task, and equating a reminder's elapsed waiting time with a deadline. These examples are described at the category level here; private bodies and per-row annotations are not published. The review does not resolve the broader cancellation-policy gate.

The aggregate lineage checker validates the input hash against v4, all label transitions, retained/deferred arithmetic and review origins. The local inventory was also checked for exact normalized-body and ID duplicates, urgent-review coverage, and absence of human/training/test/generation approvals. No reserved source bodies were read. The reviewed output hash is `390228c3f713c67029813a62b76a738989754e2c1b539c5f0a2a9ddc6fa7f6d1`.

The existing private review page and CSV are now updated to this inventory at saved version 2. The page supports compatible explicit decisions from v4 (2,709 unchanged messages) and frozen v1 (2,540 unchanged messages), subject to browser storage availability. Both export formats contain 2,709 rows; human decisions remain blank in the generated CSV. All 177 local tests pass. These delivery versions do not modify any frozen model experiment.

## Follow-up review 003: latest working inventory

A third 120-message pass read complete supplied text from 30 messages per source/model-label stratum. Model labels and explanations were hidden during reading, although the strata were known. All selected rows previously had model-only labels. The pass retained 109 messages: two urgent, 57 non-urgent and 50 unclear. Twenty retained labels changed: 11 unclear to non-urgent, two unclear to urgent, and seven non-urgent to unclear. Nine messages were excluded for privacy, missing content or language/content scope; two cancellation cases remain unresolved. [Aggregate review](../results/real_inventory_review_followup_003.json).

The current inventory has **2,698 rows: 90 urgent, 1,563 non-urgent and 1,045 unclear**, comprising 1,386 NUS messages and 1,312 Enron emails. **706 retained labels have full-text assistant review; 1,992 remain model suggestions.** All urgent labels are assistant-reviewed. No label is newly human-approved, no receipt date was invented, and no training or final-test flag was enabled. This review is not an accuracy estimate. Its two urgent additions have explicit immediate-action wording.

The [inherited group snapshot](../results/real_inherited_groups_followup003.json) verifies that this is a subset with unchanged source text, subject, receipt context and family metadata. It preserves prior connected groups even if an intermediate row was removed. There are now 267 nonempty conservative groups, largest size 79; all 14 development rows with reserved-overlap holds remain held. No reserved bodies were read and no new similarity scan was performed. Two messages identified as a reply/original pair during review were already in the same conservative group.

The 594-reference comparison and its 135 groups remain frozen at the earlier snapshot. None of this pass's 120 model-only candidates was in that assistant-reviewed comparison. Consequently its model scores are unchanged; the additional labels must not be added retroactively to its denominator.

The private review HTML and CSV retain their Library identities at version 3. Both contain 2,698 unique IDs and normalized bodies; generated human-decision fields are empty and all approval flags are false. Browser decisions can carry forward for 2,698 unchanged pairs from follow-up 002 and v4, and 2,529 from frozen v1, subject to the same browser storage limits. Prior files and decisions remain preserved. All 193 local tests pass, including conservative group/hold inheritance and refusal to inherit groups after source-context changes.
