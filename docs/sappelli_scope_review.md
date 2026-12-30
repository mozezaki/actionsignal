# Scope review of the old-release annotation pool

Thirteen SQL-source messages were reviewed by the assistant after automated overlap screening. The sample is separate from the earlier180 public-source reviews, the60 reserved human-review candidates and all private human decisions. It is not a final evaluation set and does not add human gold.

Selection first excluded five rows outside40–4000 characters,21 without a usable folder-name owner hint and38 with seen/reserved owner hints. A deterministic hash order and two-per-owner-hint cap excluded35 more and selected13 from seven inferred groups. Name-derived ownership is unverified; conservative matching reduces risk but does not prove independence. The SQL source's immediate-reply annotations were visible, so review was not blind.

| Assistant decision | Count |
|---|---:|
| Urgent | 0 |
| Non-urgent, provisional | 4 |
| Unclear, provisional | 6 |
| Hold for context/thread review | 3 |
| Total read | 13 |

The non-urgent cases include optional invitations and a current reply that supplies previously requested information. The unclear cases request information without a supported deadline or depend on unverified receipt context. Held cases contain incomplete quoted material or multiple nested requests that need attribution review. No missing text or receipt timestamp was invented. The existing cancellation-policy question was not resolved or changed by this review.

The source's immediate-reply category did not produce a clear urgent example in this small, selected sample. That is evidence against directly transferring those labels to ActionSignal, not a prevalence estimate or a judgment that all source annotations are wrong. Different labeling objectives explain much of the mismatch.

## Privacy and exposure

The automatic copy replaced15 email-pattern matches and one phone-pattern match. Names, internal address forms and some fused telephone strings remain; messages are not approved for publication. Only review code, aggregate counts and provenance hashes are public.

All13 read messages are explicitly development-exposed, training-ineligible and excluded from generation. The exposure ledger retains original body hashes and mailserver Message-IDs. The Enron intake now carries Message-ID exposure across releases, so a changed body or archive path cannot make an already viewed email appear fresh merely by defeating exact-body matching. A fixture test verifies this behavior; it is not a full new archive scan.

The original nine private holdout bodies were not read. The60 pending human-review messages were used only for automated overlap checks, not semantic review. Keep these reservations unchanged.

## Reproduction

`python src/prepare_sappelli_scope_review.py` selects the pinned review sample from local source and exposure files and refuses overwrite. `python src/record_sappelli_scope_review.py` applies explicit recorded assistant decisions only to the exact sample hash, writes a separate reviewed copy and creates its exposure ledger. Aggregate evidence is in `results/sappelli_scope_preparation.json` and `results/sappelli_scope_review.json`.

`src/audit_enron_real.py` automatically uses the local Sappelli exposure ledger when present, or accepts `--cross-release-exposure-manifest`. An explicitly missing path fails. Historical intake files and their hashes are unchanged.

Further mining of this old corporate source is lower priority than reviewing already reserved messages and collecting relevant contemporary Hebrew/English service notices. The accepted human evaluation count remains unchanged.
