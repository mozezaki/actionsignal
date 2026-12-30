# Private99-email human review

The private `ActionSignal_Email_Review.html` contains all99 candidates from the parsed Library text snapshot. Start with10-15; export partial decisions as `ActionSignal_Email_Review_Decisions.csv`. Suggested urgency labels and AI reasons are not embedded. Ordering prioritizes AI-suggested urgent rows, then flagged rows, so this is not a blind randomized study.

Claimed receipt times are displayed as unverified. A reviewer can supply a verified ISO8601 timestamp with timezone and a description of the evidence. Empty means not verified. Do not infer receipt from the sender Date header. Verification remains self-reported until the evidence is checked. Same-day cancellation ambiguity is explicitly flagged for deferral.

The page requires a reviewer name, a reason for each exported decision and a privacy/context checkbox for labeled rows. It retains edits, saves progress locally when browser storage works and exports UTF-8/BOM CSV. It makes no network requests. Browsers may restrict local-file storage; export before closing. The99 embedded bodies and row-level overlap flags remain private and must not be committed.

Export schema is `dot_email_v1`, with11 fields: id,label,privacy_checked,subject,text,note,received_at,source_sha256,reviewer,review_schema,receipt_evidence. The source hash identifies the parsed text snapshot, not verified original attachment bytes. It is intentionally distinct from the fresh-public60 review schema; do not run the older importer on this export. Import must validate provenance, preserve user edits, and leave family/split approval pending.

The dedicated importer is ready:

```powershell
python src/import_dot_email_review.py --csv data/private/ActionSignal_Email_Review_Decisions.csv --out data/private/dot_email_review_round1
```

It rejects altered source hashes, unknown/repeated IDs, invalid decisions and claimed verified receipt times without timezone/evidence. It preserves edits and unresolved CSV escapes. Receipt evidence and reviewer identity remain self-reported; human labels remain pending group audit, not final-test approval. Output is restricted to data/private and existing import folders are never overwritten. No actual human export has been received yet; five invented-data tests passed.

Build: `python src/build_dot_email_review.py` (private source files required). Fixture verification: `node tests/check_email_review_ui.cjs data/private/dot_email_intake_v1/ActionSignal_Email_Review.html`. The Node check substitutes invented texts before executing the page script; it tests export/privacy guards, verified-time syntax/evidence guards, CSV escaping, navigation and autosave. It is not an interactive browser download test.
