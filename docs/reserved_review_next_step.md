# Next human-review step: 59 reserved candidates

A new private offline page, `ActionSignal_Reserved_Review_59.html`, contains 20 NUS SMS and 39 Enron emails from the original reserved batch. The one candidate with a source-group overlap hold is omitted. The original 60-message snapshot and its review page are preserved. These are existing reserved candidates, not additional real messages.

The assistant has not semantically read or labeled these bodies. Preparation only applies the existing ID-based hold sidecar and copies the permitted fields into a label-blind page. Neither model suggestions, retrieval hints, contributor/mailbox identifiers nor source dates are embedded as context. The separate nine private reserved candidates remain untouched.

## Daniel's steps

1. Download the HTML and open it in a browser. Enter your reviewer name. Start with 10-15 messages; partial exports are supported.
2. Choose urgent, non-urgent or unclear using the page's policy. Defer unresolved cases and exclude unsuitable content. Check redaction and preserve the action/deadline evidence. Add a short reason. Do not invent receipt dates or force class quotas.
3. Click **Export reviewed CSV** and return the resulting `ActionSignal_Reserved_Review_Decisions.csv`. Export before closing. The page makes no network requests; autosave depends on the browser and origin.

If compatible old answers are available in the same browser storage, the page retains answers only for the 59 included IDs and leaves the old storage untouched. Otherwise, the earlier exported CSV remains the durable record; do not assume browser migration succeeded.

Receipt timestamps are still unknown. `Unclear` is a valid class, not a wasted message. Urgent coverage and native Hebrew coverage are not guaranteed by this batch. Human review alone does not establish independent final-test eligibility: privacy, policy, semantic-family/exposure checks and an evaluation lock remain required.

## Import and provenance

For the new page:

```powershell
python src/import_reserved_review.py --csv <returned-csv> --out data/private/reserved_review_import_round1
```

For an older 60-message export, add `--source data/private/fresh_public_review_v1/candidates.jsonl`. The importer validates the source hash and CSV schema using the existing validator, then applies the current hold sidecar. A human label on the held candidate is preserved as a human decision but stays `human_reviewed_overlap_hold`. All records remain unassigned and unapproved for training, generation, public release or final evaluation.

Use a fresh output directory for each partial export. Reconcile later exports by ID before any dataset merge; never append them blindly. Reviewer identity is self-reported, not independently authenticated. No human decisions from this batch have been imported yet.

Public evidence is in `results/reserved_review_v2_preparation.json`. The HTML and source subset remain private. Python fixtures test hold coverage, unchanged inputs, invalid approvals, label-blind payloads and importing older held decisions. Node checks execute page logic only after replacing the real payload with invented messages; they test CSV guards, escaping, navigation and autosave. These are functional checks, not actual human labels or an interactive rendering certification.

## Published files in this update

Only generic code, fixture tests, documentation and aggregate preparation counts are published: `src/prepare_unflagged_reserved_review.py`, `src/import_reserved_review.py`, `src/check_reserved_review_preparation.py`, `tests/test_reserved_review_v2.py`, `results/reserved_review_v2_preparation.json`, this guide, the README/checklist links and the CI checker step. No message bodies or returned human decisions are published.
