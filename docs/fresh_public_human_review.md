# Fresh real-message human review batch

Prepared60 candidates for Daniel:20 NUS SMS and40 Enron emails. Selection is automated; the assistant has not read these selected bodies for semantic review, assigned labels or run models on them. Labels remain blank. The private browser page is saved separately for Daniel and is not published in GitHub.

Each SMS comes from a contributor absent from the previous viewed sample; each email comes from a previously unviewed mailbox. The Enron prefix pilot is included in the seen-mailbox exclusion. One row per contributor/mailbox is selected, prioritizing the pre-existing action-and-time retrieval stratum and sorting by a fixed salted hash. This is an enriched candidate sample, not natural prevalence or guaranteed urgent examples.

Automated comparisons against prior public reviews, historical/private reviewed messages and the72 accepted new synthetic rows screen exact bodies, normalized subjects, masked templates and character5gram similarity. No selected row triggered those checks. This does not establish conversation independence or freedom from pretrained-model exposure. The separate nine reserved private candidates were not read. Review-source and input hashes are recorded in `results/fresh_public_review_preparation.json`.

All receipt times are unknown. The page never treats source dates as receipt dates and tells the reviewer to retain uncertainty when timing cannot be established. Same-day cancellation cases under the pending policy can be deferred. Automated redaction is incomplete; the reviewer must check privacy and preservation of context before exporting an included label.

The page supports partial CSV export, required reviewer name and decision reasons, privacy/context confirmation, browser autosave and spreadsheet formula escaping. No suggested labels or mailbox/contributor identities are embedded. Source message bodies can still contain names pending the reviewer's edits; the page remains private. Node fixture checks passed for syntax, export guards, actual BOM/CRLF, navigation, autosave restoration and formula escaping. This is a logic check, not an interactive browser rendering/download test.

Private artifacts: `data/private/fresh_public_review_v1/` contains source records, the redacted review copy, reservation ledger, summary and HTML. These IDs are reserved for human review and must not be included in further semantic development review, generation prompts or training. A future importer must validate the exact source hash and IDs, reviewer, reasons, label values, privacy checks and edited context. Defer/exclude decisions are not gold labels. No test split is locked by exporting a CSV.

Reproduce with `python src/prepare_fresh_real_review.py`, then `python src/build_fresh_real_review.py`, using fresh output paths. The snapshot depends on the exposure ledgers and source files recorded in the summary; changed inputs require a separately versioned batch. Run `node tests/check_fresh_review_ui.cjs <private HTML path>` to exercise the page on invented fixtures without printing real content.

## Importing a returned CSV

Run `python src/import_fresh_real_review.py --csv <returned CSV> --out data/private/fresh_public_review_import_round1` with a fresh output directory. The default source is this exact60-row snapshot. Partial reviews are accepted. The importer checks the full source hash, exact schema, unique known IDs, blank receipt timestamps, reviewer name, decision reason and privacy confirmation for labeled rows. It preserves edits and raw exported cells; ambiguous spreadsheet-escape prefixes are flagged instead of guessed away. Reviewer identity is self-reported in the CSV, not cryptographically authenticated.

Included labels become `human_reviewed_pending_group_audit`; deferred/excluded rows have no label. All remain unassigned, unavailable to training/generation and unapproved for public release. Importing is not the final privacy/scope/group audit or an evaluation lock. A later partial export must be reconciled by ID against prior imports, never appended blindly. No real decisions have been imported from this new batch yet.

Seven fixture tests cover edits, partial review, source/hash/schema/timestamp tampering, repeated IDs, required reasons/privacy, deferred/excluded handling, Unicode/CSV quoting, spreadsheet escaping and generation restrictions. The Python suite now passes113 tests; review-page Node checks also pass. Fixtures are explicitly invented and do not count as human decisions.
