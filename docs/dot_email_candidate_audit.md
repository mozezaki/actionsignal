# Dot email collection: first audit

Follow-up: assistant review retained all15 flagged family links after comparing core content with prior representations. Nine are linked to historical development and must stay out of an independent final test; six link to other earlier collections. Total assistant exposure is now20 of99 candidates. Two cancellation-policy holds and one omission of quoted deadline context are recorded. No urgency labels or human approvals were changed. See `results/dot_overlap_review.json`. The findings below describe the initial structural screen; its automated flags alone were not the semantic review.

30 December2026. The attached CSV contains99 AI-screened email candidates:55 Hebrew and44 English. Suggested labels are10 urgent,50 non-urgent and39 unclear. None are newly human-approved, imported into model training, or assigned to final evaluation.

The file-transfer helper failed. A complete native Library text read (lines1-100, including the header) made a content-level audit possible. The local private snapshot is the parsed text representation, not claimed byte-identical to the original108,896-byte attachment. Its hash must not be cited as the original file hash. Both source identity and this limitation are retained privately.

## Findings

- All21 requested columns and all99 rows passed structural checks. Training/generation flags remain false; human labels are blank and splits unassigned.
- Source family IDs identify83 families;28 rows occur in12 repeated families. These groups need confirmation.
- Fifteen rows have possible links to existing project material:9 to historical development,3 to the pending38 human decisions and3 to the provisional7 AI reviews. These are conservative automated matches, not15 confirmed duplicate emails. No row matched the reserved public60 under these checks; absence of a match does not prove independence. The private reserved nine were not read.
- All99 receipt fields claim Gmail internal dates. Their timezone syntax is valid, but the supporting mailbox metadata has not been verified here. Keep these as claimed receipt times until evidence is checked.
- Ninety-two rows have no structured deadline field. This is not automatically a defect or an unclear label: messages can contain relative timing or need no action.
- One of the five semantically viewed examples is a same-day appointment cancellation with no explicit action. Its suggested non-urgent label should remain deferred while the cancellation policy is unresolved.
- No automated email/URL/long-number/encoding/scope pattern flags appeared. This is not proof that all private details were removed. One escaped CSV field is preserved for review.

Dot's notes state that whitespace was normalized and irrelevant footers/quoted history omitted. Do not describe these as complete verbatim email originals. The99 rows should not simply be added to an existing real-data total: overlap and family review must come first.

## Next step

Prepare a private human review batch with urgent candidates and unresolved/overlapping rows clearly marked. Verify receipt evidence, privacy and family membership before assigning validation/test splits. Keep source suggestions separate from human labels. All99 have Dot AI screening exposure; only five were semantically read by this assistant during this audit. Automated comparison of the remaining rows is not semantic review.

Reproduce the aggregate audit with `python src/audit_dot_email_snapshot.py` after providing the private parsed snapshot and provenance record. Public `results/dot_email_candidate_audit.json` contains counts and hashes only; bodies and row-level matches remain private.
