# Final-evaluation lock: required evidence

The final scoring stage is pending. `config/final_evaluation_pending.json` is intentionally incomplete. Running the preflight against it returns `blocked`, with zero model executions. Do not change its booleans merely to make the check pass.

```powershell
python src/check_final_evaluation_lock.py --manifest <private-lock.json>
```

The checker validates recorded metadata and file integrity. It does not authenticate a reviewer, judge privacy, establish semantic source independence or execute models. Those reviews must occur first and be documented. This preflight is required by the final protocol; the existing development runners remain separate and are not converted into final-test runners by this change.

## Before creating a private lock

1. Import Daniel's label-blind review CSV with `src/import_reserved_review.py`. Preserve reviewer decisions, source hashes, edits and all overlap holds. Do not treat AI labels as human labels.
2. Resolve the cancellation policy. Complete privacy/scope, receipt and source/family audits. Keep unknown receipts unknown; preserve every rejected or held record and its reason.
3. Choose the declared full or small-data evaluation route from `final_evaluation_protocol.md` using data availability, not held-out predictions. Freeze model revisions, examples, code, training settings and planned metrics before scoring.
4. Write audited evaluation snapshots and a private lock with their actual hashes. Run the preflight. After it passes, run all declared systems without tuning on the resulting predictions.

There is no completed lock, new approved test split or final score at present.

## Manifest contract

Required top-level fields are `schema_version=1`, `status=locked`, and `evaluation_scope` equal to `independent_final` or `exploratory_human_reviewed`. The latter must not be described as passing the original independent final-test target.

All six recorded gates must be true: `human_review_complete`, `policy_resolved`, `privacy_audit_complete`, `family_audit_complete`, `receipt_audit_complete`, and `model_and_prompt_lock_complete`.

The `artifacts` mapping must reference actual project-relative files and their SHA-256 digests for:

- `human_review`
- `policy`
- `privacy_audit`
- `family_audit`
- `receipt_audit`
- `model_prompt_lock`
- `training_manifest`
- `exposed_group_ledger`

The group ledger contains `training_groups` and `development_groups`. An `independent_final` claim additionally requires `independence_audit_ref` naming a verified artifact entry. Merely hashing an audit document does not make its assertions correct; the checker cannot independently verify their truth.

`evaluation_splits` contains `test` and, when available, `validation`. Each descriptor records `path`, `sha256` and `rows`. Paths must resolve inside the project. Empty splits, wrong hashes/counts, duplicate IDs and overlapping source/family groups are rejected. The two alternative training arms may share matched scenario families; evaluation groups must not overlap either arm, development, or the other evaluation split.

The `independent_final` scope also checks this project's original 50-validation/100-test and 25-per-test-class targets. A smaller sample must use the declared exploratory scope. These counts are project choices, not professor requirements or a mathematical guarantee of independence; size alone never certifies a test set.

## Audited evaluation rows

Rows retain the original message and provenance fields and must provide the following checked metadata:

| Field | Required value or evidence |
|---|---|
| `id`, `text`, `label` | Unique ID, nonempty text, urgent/non_urgent/unclear |
| `reviewer_type`, `human_label_provided` | human, true |
| `reviewer`, `review_note` | Nonempty strings from the supplied review |
| `privacy_checked`, `family_audit_passed`, `scope_audit_passed`, `receipt_audit_passed`, `evaluation_approved` | true, only after actual audits |
| `independent_test_hold`, `development_exposed`, `training_eligible`, `generation_input_allowed` | false |
| `split`, `split_group` | Matching validation/test assignment and confirmed conservative group |
| `content_origin`, `context_origin` | real, observed_or_unknown |
| `received_at` | Original verified zoned timestamp, or unknown |
| `receipt_time_verified` | false for unknown timestamps; true only with observed receipt evidence |
| `receipt_evidence_ref` | Required for any populated receipt timestamp |

An unknown timestamp does not disqualify a real message. The human label may still be urgent when immediate action is explicit, or unclear when missing timing prevents a decision. Simulated context and synthetic wording are excluded from this natural-message evaluation. Any later simulated-context training experiment must retain separate provenance and parent-group assignments.

The importer deliberately does **not** populate the audit approvals or assign a test split. A later audited snapshot must do so explicitly, retaining links to its input decisions and audit records. Do not silently promote the 594 AI reference labels or the 2,698-message working inventory.

## Public update scope

This update publishes only the gate checker, invented fixture tests, pending marker, corrected model-status metadata, protocol amendment, this contract and checklist links. No reserved bodies, human decisions or completed private lock are published. Existing model revisions and all completed scores remain unchanged.
