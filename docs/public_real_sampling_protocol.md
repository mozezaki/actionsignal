# Public real-message screening protocol

Status: prospective intake protocol, 30 December 2026. No final test split or gold labels are created by these scripts. Keep large synthetic expansion paused during source evaluation.

## Full Enron screening

Use the official CMU 2015-05-07 archive, retain its URL and SHA-256, and verify the cached bytes before scanning. Do not extract archive member paths onto disk. Save selected raw emails only under generated safe IDs inside ignored `data/external/`.

`python src/audit_enron_real.py` performs these steps:

The archive can be fetched with `python src/download_enron_archive.py`. This downloader preserves an existing interrupted prefix, validates ranged responses and caches completed chunks. Do not run two downloaders against the same destination. Inspect any prior assembly or completed archive before retrying. The final whole-archive hash is checked by the screening command.

If an external restriction interrupts transfer, preserve the partial bytes and stop waiting jobs. A local contiguous prefix can be screened separately only with `incomplete:true` in its manifest and `--allow-incomplete`. This is a development-only convenience sample with archive-order bias; it must not be reported as the complete corpus. Do not retry through alternate transports to bypass network policy. The full-transfer job is currently stopped after such a block.

1. Scan the complete archive, rejecting files over64KB and non-plain-text or multipart messages. Restrict decoded body length to40–4,000 characters without silently truncating text.
2. Deduplicate normalized full bodies globally. Archive order determines which duplicate occurrence supplies mailbox metadata; this is a documented bias, not proof of authorship or independence.
3. Use action/time keyword matches only to create retrieval strata. Keep up to5 hash-ranked examples per mailbox per stratum; selection uses a fixed42 salt.
4. Select up to300 action-and-time,150 action-only and50 other messages. Round-robin across deterministically shuffled mailboxes before taking another example from each mailbox. Report shortfalls rather than filling from a single owner.
5. Keep original Date headers and parsed timezone-aware sent timestamps separate from `received_at`, which stays null. Dates in quoted messages are not receipt metadata. Preserve full selected raw messages locally for later thread review.
6. Record counts, source/runner hashes, parse failures, duplicate removals, sampled mailbox coverage and limitations. Every row starts unreviewed, unassigned and ineligible for training or generation.

The archive is old corporate correspondence and may have been in model pretraining. A newly chosen split does not make it an unseen-model test. Any final results must distinguish public-corpus diagnostics from fresh private notification evaluation.

## Semantic review and acceptance

First review a reproducible sample across retrieval strata for source suitability. Record scope separately from urgency. A match for 'please', 'meeting' or 'by' is not evidence of an urgent notice.

Acceptable scope includes understandable personal messages, work coordination, administrative requests, payment or service notices, and appointments. Intact greetings, acknowledgements and ordinary personal conversation with no required task belong to non-urgent; low informational content alone is not a scope rejection. Exclude unusable/context-free fragments, clinical interpretation, authentication recovery/code content, known scams, unrelated mass marketing/news and explicit intimate material outside this project. Sampling may emphasize actionable notices, but do not present the enriched sample as natural phone-message prevalence. This scope clarification is versioned as `ordinary_personal_messages_included_v2`; nine earlier NUS exclusions were revised in a separate copy.

Retain ambiguity when the message falls within scope but required action or timing is genuinely missing. Do not label every out-of-scope fragment 'unclear'; scope rejection and uncertainty are different decisions. Do not invent missing times, recipients, or consequences. Relative timing must be interpreted according to the frozen task policy and any explicitly documented timestamp assumptions.

Assistant review produces provisional AI annotations. Human-reviewed evaluation remains an unmet gate unless an actual human decision is recorded. No source's intent, spam or priority label maps automatically to urgent/non_urgent/unclear.

Before final partitioning, check near-duplicate text, quoted threads, normalized subject families, contributor concentration and overlap across Enron variants. Do not mix an Enron sentence annotation with its source email across train/test. Real evaluation text, translations and paraphrases remain forbidden generation inputs.

Track the30 source-suitability pilot IDs in `prefix_fit30.jsonl` as development-exposed, along with their near-duplicate/thread families. Do not silently promote them into a newly independent final test. If the complete archive sample includes them, flag them for development use or replacement before evaluation locking.

Later semantic reviews are recorded in `development_exposure.jsonl` using IDs and raw/body hashes. Pass the ledger with `--exposure-manifest` when screening a cached-prefix directory; otherwise the runner looks for it in its source directory. The current ledger covers70 reviewed messages. An old snapshot's exposure flags describe the time it was created and must not override later review records. Exact exposure checks do not replace thread/family grouping.

Pending policy decision: whether a same-day cancellation requiring a change of plans qualifies as urgent without an explicit request. This is a task-definition choice raised with Daniel, not an invitation to silently change prior labels. Leave affected new candidates unlabeled until resolved.

Create a local review copy with `python src/prepare_public_real_privacy.py --data <candidate-jsonl> --out <fresh-local-directory>`. This replaces a conservative set of contact, booking, ticket and access-code patterns. It preserves original files and records transformation hashes. It never approves publication or training. Review residual names, addresses, codes, source metadata and semantic preservation before releasing an example; do not publish the entire review copy based on regex results.

## Source decision

Volume alone is not acceptance. Report the actual reviewed denominator and exclusions by reason, then select a modest domain-relevant supplement. Keep original source snapshots and historical experiment results unchanged. If public corpora mainly provide workplace messages, say so rather than presenting them as a representative medical/billing/consumer-notification dataset.
