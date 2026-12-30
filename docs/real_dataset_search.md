# Real-data expansion audit, 30 December 2026

Large synthetic expansion is paused at Daniel's request. Expand the real candidate pool first, while keeping all historical results intact. Public real messages are candidates, not automatically independent evaluation gold: old corpora may be in model pretraining, source labels differ from our policy, and thread/template duplication must be checked.

## Source shortlist

| Source | Evidence and role | Decision |
|---|---|---|
| [NUS SMS](https://github.com/kite1988/nus-sms-corpus) | Author release: 55,835 English SMS. [Paper](https://arxiv.org/abs/1112.2468) describes collection and public-domain development methodology; do not invent a CC0 license. | Downloaded pinned XML snapshot for local screening. Weak match to service notifications; potentially useful personal/work supplement. |
| [CMU Enron](https://www.cs.cmu.edu/~enron/) | About 0.5 million real corporate emails. Website estimates1.7GB; current HTTP response reports443,254,787 compressed bytes. Research distribution with privacy guidance; not a blanket MIT text license. | Full archive download started but not yet verified complete. Screening runner and prospective protocol are ready. Old workplace domain limits generalization to contemporary phone notices. |
| [Verified Enron Intent](https://github.com/Charlie9/enron_intent_dataset_verified) | Downloaded and counted3,655 sentences:1,252 positive and2,403 negative; source reviewed by one individual. Repository declares MIT. | Auxiliary action-detection resource, not urgency gold. Sentence fragments omit dates/context. Overlaps Enron and must not be counted as an independent source. |
| [Sappelli email annotations](https://cs.ru.nl/~msappelli/data/) | Enron task/intent annotations from two annotators include time sensitivity. | Potential useful annotation source; download, matching and distribution conditions still unverified. Avocado underlying emails require separate licensed access. |
| [Now, Later, Never](https://empushy.github.io/momm22/) | Real app notifications collected over 550 days; multi-label urgency annotations with at least three workers. | Closest related work. Downloadable corpus not verified. Our labels are not the same. |

The push-notification study already examines augmentation, time expressions and delivery date. Our contribution must be supported by matched bilingual contrast experiments and explicit missing-context/action policy evaluation, not a claim to invent urgency classification or time features.

No free, usable native Hebrew notification corpus has been verified in this search. Translated English messages must not be described as naturally received Hebrew data. NotifAI is synthetic. Public email-priority datasets with GPT-generated labels do not solve the human-evaluation requirement.

## Reproducible NUS screening

Snapshot revision: `bf0a365170d324e61e4025edf363d400f1edd1a6`.
ZIP SHA-256: `bf73d77fce35c703dab21826cd2c1698205358c2c25b2d43da1f08671b825bdc`.
Raw and sampled text stay under ignored `data/external/nus_real_audit_v1/`.

Run `python src/audit_nus_real.py` against the cached ZIP and source manifest. The importer refuses to overwrite prior screening output. It excludes India and unknown country metadata, deduplicates normalized text, enriches action/time keyword matches, samples with seed42, and caps each contributor at20 sampled messages. These are retrieval controls, never automatic labels. Country metadata describes the contributor; it does not prove the origin or subject matter of each message.

- 55,835 raw messages.
- 9,638 excluded by country/missing-country or empty-text gate.
- 5,344 exact normalized duplicates removed from the remaining pool.
- 40,853 unique eligible candidates:356 action-and-time keyword matches,1,251 action-only matches,39,246 others.
- 488 selected across80 contributors:288 action-and-time,150 action-only,50 other. The planned500 was not reached because the contributor cap prevented filling the300-row first stratum. No replacement with repetitive examples.
- Zero approved urgency labels or accepted training messages. All split assignments remain unset, training is disabled and generation use is forbidden.

Source message times are retained separately. They are not verified receipt timestamps and timezone interpretation is unresolved. Collection dates must never substitute for receipt dates.

An assistant read30 complete sampled messages, ten randomly selected per stratum with seed73. Many were conversational fragments, social suggestions or acknowledgements even in keyword-enriched strata. Some contained immediate requests or work coordination. This is a qualitative suitability check, not a completed labeling round or a population relevance estimate. The source should supplement, rather than dominate, the consumer-notification evaluation. The30-row sample is saved locally as `fit_sample30.jsonl`; no human approval is claimed.

## Next gates

Enron Intent is pinned at `766ea1bdd9d54875eff4b3ed229fc39ae4dc3c39`; source file hashes and counts are in `results/enron_intent_intake_summary.json`. All3,655 local normalized rows are unreviewed under our urgency policy, unassigned, training-ineligible and forbidden generation inputs. Reading the start of the positive file confirmed that optional invitations and undated requests coexist with deadline-related statements; positive intent cannot be mapped to urgent.

The full-archive Enron screening procedure is documented before execution in `docs/public_real_sampling_protocol.md`. Its parser has fixture tests for sent-versus-received date separation, malformed dates, duplicate normalization and exclusion without truncation. Passing fixtures is not a completed source audit. The test suite now passes97 tests.

## Enron prefix suitability pilot

While the complete archive downloads, a separate pilot inspected the first5,000 file members of the available compressed prefix. This covers only3 mailboxes and must not be presented as a complete archive scan or representative sample. It found3,937 unique length-eligible bodies, including1,187 action-and-time keyword matches. Thirty of those matches were selected by sorting SHA-256 of `pilot73:` plus the source ID, then taking the first30.

The assistant read all30 complete selected bodies and recorded scope decisions locally:12 candidate notices,16 needing thread/context review,2 scope exclusions. These are suitability decisions, not urgency labels. Candidate notices include requests with deadlines, scheduling changes, confirmations and optional event notices. The thread cases demonstrate that quoted deadlines and requests cannot automatically be attributed to the current message. Travel examples also retain identifiers that require redaction before any public use.

Aggregate evidence is in `results/enron_prefix_fit_summary.json`. Source rows and per-row review notes stay local under `data/external/enron_real_audit_v1/`. None has been assigned to training, validation or test; none may be used for generation. The pilot's viewed rows must be recorded as development-exposed if they reappear in the later full-archive sample.

One policy edge case was raised with Daniel: same-day cancellation notices can require an immediate change of plans without an explicit reply/action request. The current action-only rule can call these non-urgent. His preference is pending; no policy or historical label has been changed. Final labeling and policy freeze must resolve this explicitly, with any resulting policy revision versioned separately from historical results.

## Additional source checks

- Zenodo API record7368962 resolves to the urgency-paper record whose only listed file is `MoMM_2022___short___preprint.pdf` (133,477 bytes, file endpoint record7368963). This verifies that this specific deposit does not provide the notification corpus; it does not prove that the corpus is unavailable elsewhere. No author contact or paid service was initiated.
- [Notification Priority Classification Using Semantic Analysis](https://github.com/sofiasanjose/Notification-Priority-Classification-Using-Semantic-Analysis) is a closer topical match. Its README claims742 original/737 processed real notices and10 apps. The inspected source CSV instead has755 rows,340 distinct exact stripped text strings,415 repeated-text rows and69 app names; one text repeats10 times. CSV SHA-256: `c9c57100bd53ea5534960df35942ed226eab3d307ed1fac2feb8cb99cb50ceab`. The repository tree inspected was `0ddd27b7a36d714f915cf972b6dfe72f6cb313d9`. The root tree did not show a license file, and the collection method and origin of timestamps remain unverified. The accompanying course-report PDF was fetched but not parsed because the local PDF reader dependency was absent. **Hold: do not count as verified real data or import source urgency labels.** Repetition and documentation mismatch are quality flags, not proof of synthetic authorship.
- Full Enron transfer was restarted as validated HTTP ranges using `src/download_enron_archive.py`, reusing68,157,440 bytes of the original prefix. Four workers fetch4MiB chunks with Content-Range, length and ETag checks. The complete archive still requires successful assembly, hashing and full screening. Partial bytes are not a completed download.

An end-to-end fixture archive now verifies duplicate removal, development-exposure propagation, empty approval fields and overwrite refusal.98 tests pass. This verifies the implementation on fixtures, not real-source semantic quality.

## Privacy preparation for the Enron pilot

`src/prepare_public_real_privacy.py` created a separate local redacted copy of the30 reviewed pilot emails. It replaced59 matched items across14 rows:20 email addresses,20 telephone numbers,5 booking references,2 loyalty identifiers,3 URLs,7 ticket numbers,1 account identifier and1 access code. Aggregate counts and input/output/runner hashes are in `results/enron_prefix_privacy_summary.json`.

This is conservative automated preparation, not comprehensive anonymization. Names, addresses, unrecognized codes and source mailbox metadata still require review. No row is approved for public release, human-approved, training-eligible or available to generation. The original text and existing labels remain unchanged. The current tests check preservation of example deadlines and amounts, identifier replacement and no implicit approval;101 tests pass. Private/local copies and source emails are not included in the public commit.

## Transfer interruption and local continuation

The ranged transfer later stopped with an executor network-policy block for `www.cs.cmu.edu:443`. No alternate transport was used to bypass the block. The waiting full-archive job was stopped. The68,157,440-byte original prefix and53 completed adjacent chunks were preserved and assembled locally into a separate290,455,552-byte prefix (65.53% of the443,254,787-byte expected archive). This is not a completed download.

`results/enron_partial_source_manifest.json` records the partial-source hash and transfer status. Broader local screening uses an explicitly incomplete manifest and `--allow-incomplete`; the runner rejects an incomplete source unless this flag is supplied. Its output must retain incomplete-source and archive-order bias warnings. It does not replace a complete scan or establish representative mailbox coverage.102 tests pass after adding the incomplete-source gate.

The first cached-prefix pass reached more than300,000 files but stopped on the final truncated member before writing a sample. Handling was corrected for the specific expected `unexpected end of data` condition under the explicit partial-source flag only; checksum and unrelated read errors still fail.103 tests pass. The corrected local scan completed and saved500 candidates.

## Completed cached-prefix screening

- Inspected314,027 archive entries, including the final incomplete member; retained132,117 unique short plain-text bodies after141,269 exact-body duplicate removals,39,924 format/length exclusions and716 raw-size exclusions.
- Selected500 rows from89 mailboxes:300 action-and-time keyword matches,150 action-only matches,50 other rows. The available source is incomplete, and keyword strata are not urgency classes.
- All500 have parseable timezone-aware sender Date headers; **zero have verified receipt timestamps**. Do not silently substitute sent time into the receipt-time field.
- Zero selected rows exactly match the30-message suitability pilot by source ID or normalized body. This does not establish thread/family independence, human review, or freedom from model pretraining exposure.
- All500 remain unreviewed under the urgency policy, unassigned and ineligible for training/generation. See `results/enron_cached_intake_summary.json` for source/runner hashes and counts.
- A separate local review copy redacted994 matched items across237 rows (271 phone numbers,139 URLs,579 email addresses,2 booking references,2 ticket numbers,1 loyalty identifier). See `results/enron_cached_privacy_summary.json`. Residual names, addresses, IDs and semantic preservation still require review; zero public-release approvals.

The current message-level public review pool is988 candidates:488 NUS SMS plus500 Enron emails. The3,655 Enron intent sentences are tracked separately and must not be added as3,655 full notifications. No accepted-real-label count has increased from these imports. Next steps are scope review, source/thread grouping and privacy verification, followed by clearly attributed annotations under the frozen policy.

## First semantic review of the500-email sample

The assistant read40 complete redacted messages and recorded explicit decisions:30 provisional labels (2 urgent,14 non-urgent,14 unclear),9 scope exclusions and1 hold for relative timing without verified receipt time. These are AI judgments, not human gold or public-release approvals. Aggregate evidence and source/decision hashes are in `results/enron_semantic_review_round1.json`; per-message notes and text stay local.

Sampling deliberately enriched immediacy language:20 hash-ranked examples from47 whole-text keyword hits plus10 other examples; then10 additional examples with such terms before common quote markers and bodies no longer than3,000 characters. This adaptive sample cannot estimate natural class prevalence. Both urgent examples share a performance-feedback reminder family, so two rows provide only one provisional urgent family. A third related reminder permits starting immediately but gives an absolute completion date; permission is not an immediate deadline.

False keyword cues occur in quoted completed requests, sender promises, conditional instructions, optional promotions and misdelivery footers. Exclusions include unreadable attachment-only content, authentication recovery material, promotional/news content and a visibly incomplete message. The redacted copy still contains residual identifiers, reinforcing the requirement for manual privacy checking.

All40 are now development-exposed; this supersedes their initial unreviewed exposure flags in the immutable screening snapshot. The local `development_exposure.jsonl` ledger now records70 IDs plus raw/body hashes, combining this batch with the earlier30-message suitability pilot. `audit_enron_real.py` accepts this ledger by default in its source directory or through `--exposure-manifest`; explicitly missing ledgers fail. Thread and near-duplicate exposure still require grouping. No final test has been locked or evaluated.

## First NUS semantic review and combined progress

The assistant read60 complete SMS from35 contributors, excluding the earlier30 suitability examples. Selection used20 immediacy keyword matches,20 other action matches and20 other messages, hash-ranked with the `nus-review1:` salt and capped at3 rows per contributor across strata. Decisions:43 provisional labels (8 urgent,15 non-urgent,20 unclear),14 exclusions and3 timing/rescheduling holds. Aggregate source/decision hashes are in `results/nus_semantic_review_round1.json`.

The8 urgent SMS come from8 distinct contributors; this improves observed contributor diversity but does not prove independent conversations or templates. Direct ASAP requests differ from sender promises, optional offers and get-well wishes. Two similar meeting-existence questions have been marked as a provisional common template. Garbled text, unrelated social conversation and clinical triage advice were excluded. These scope judgments still require a consistency audit; they are not a universal taxonomy of phone messages.

All60 reviewed SMS are development-exposed, unassigned to final evaluation, forbidden generation inputs, and not approved for public release or training. The local NUS exposure ledger under `screen_v1/development_exposure.jsonl` now contains90 IDs and normalized body hashes, including the earlier30 suitability rows. This ledger must be merged with any future split plan; original screening flags are historical snapshots.

Across both new public sources, semantic review has covered100 messages:73 provisional AI labels (10 urgent,29 non-urgent,34 unclear),23 exclusions and4 holds. This is separate from the earlier qualitative suitability samples, the38 existing human private decisions, the7 provisional private-email labels and all synthetic data. **Zero new human gold labels are claimed.** `src/summarize_public_real_reviews.py` validates AI attribution, development exposure and disabled approval/training flags before producing `results/public_real_review_progress.json`. Input-file hashes are recorded; no text or identities are included in the public summary.

## Second SMS batch and scope consistency revision

The second batch adds80 previously unread action-keyword SMS, sampled deterministically with `nus-review2:` and a maximum3 rows per contributor (43 contributors). Full-message assistant review produced75 provisional labels (7 urgent,38 non-urgent,30 unclear),3 exclusions and2 holds. Source and decision hashes are in `results/nus_semantic_review_round2.json`.

Consistency review found that some intact ordinary personal conversation was excluded while similar acknowledgements were retained. To match the intended phone-message task, the scope now explicitly retains ordinary personal messages with no required task as non-urgent. Nine prior NUS exclusions were revised to provisional non-urgent in `reviewed_scope_v2.jsonl`; the original reviewed file and decisions remain unchanged. `results/nus_scope_consistency_revision.json` records this change. Urgency timing rules and historical model results were not changed; the cancellation question remains pending.

**Current combined semantic review:180 messages,157 provisional AI labels (17 urgent,76 non-urgent,64 unclear),17 exclusions and6 holds.** The earlier100-row totals above are historical snapshots. Counts still exclude private human decisions, private AI reviews, suitability-only reads and synthetic messages. All reviewed rows are development-exposed; NUS exposure now covers170 rows including its earlier30 suitability messages.

The157 labeled rows passed the existing automated family screen:155 provisional wording/subject components, with the three performance-feedback messages linked by subject. This is **not155 confirmed independent examples**. NUS labels span51 contributors, and its15 urgent rows span14 contributors. Manually suggested SMS template links and contributor grouping remain outstanding. All157 lack verified receipt timestamps; one residual long-number identifier was flagged. No private/historical development comparison was performed, so those overlap fields are null. See `results/public_real_family_audit.json`.

For reproducibility, `data/annotations/public_real_ai_reviews_v2.csv` publishes the180 source record IDs, decisions, provisional labels, AI attribution, scope version and exposure flags. It contains no subjects, message bodies, private email data or identities; the adjacent manifest records file/input hashes. These metadata are development annotations, not human gold, training data, or final-test labels.

1. Sample full Enron messages for domain relevance before a large annotation investment; retain source dates without fabricating receipt-time semantics.
2. Review candidate scope, redact remaining identifiers and group threads/templates/contributors before assigning splits. Do not force rare urgent labels.
3. Keep AI annotations explicitly provisional. Final human-reviewed evaluation remains an outstanding requirement.
4. Resume matched synthetic expansion only after real coverage and source limitations have been assessed. No evaluation text or paraphrase may enter generation prompts.

## Exposure ledger refresh

The NUS intake now reads the existing `screen_v1/development_exposure.jsonl` ledger by default, or an explicit `--exposure-manifest` (missing explicit paths fail). Matching uses source ID or normalized body hash, preserving exposure even if an exact duplicate has a different ID. A fresh `screen_exposure_v2` run reproduced the same488 IDs in the same order and correctly marked170 previously viewed messages. Original screening and reviews remain unchanged. No labels or split assignments were promoted.104 tests pass. Aggregate evidence is in `results/nus_exposure_refresh_summary.json`; an unflagged row still needs thread/template/contributor checks before any independence claim.

## Follow-up source audit

The Sappelli annotation CSV is now downloaded and structurally audited:1145 rows,1120 distinct IDs,112 non-repeated IDs with both annotators marking immediate reply. No source-to-body mapping or ActionSignal urgency labels are accepted. Further unsuitable corpora and recent PersoNo related work are documented in [real_source_followup.md](real_source_followup.md).
