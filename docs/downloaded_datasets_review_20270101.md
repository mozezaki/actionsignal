# Desktop dataset intake and review

This document records the initial intake and first review pass. The [completed expansion report](real_scale_expansion_20270101.md) supersedes its review-progress counts: the Enron shortlist is fully processed and a separate 3,000-row real-source pool has been screened. The first 60 were never the total available data.

Updated 1 January 2027. The user supplied four files in `Desktop/msg_datasets`, representing three datasets and one duplicate archive. Original files were read without modification. Download URLs and redistribution licenses were not supplied; CSV release attribution remains provisional. No message bodies were published.

| File | Rows | Finding | Disposition |
|---|---:|---|---|
| `emails.csv` | 517,401 | Much larger than the earlier partial Enron download | Streamed, deduplicated, exposure-filtered; 270 candidates selected |
| `archive (1).zip` | Same CSV | Decompressed member hash exactly matches `emails.csv` | Duplicate; do not count twice |
| `smsCorpus_en_2015.03.09_all.sql` | 55,835 | 55,829 exact normalized-body matches to existing NUS XML; remaining six match the same source ID after replacing XML-forbidden control characters with spaces | No new messages established |
| `spam_assassin.csv` | 5,796 | All 3,900 target-0 rows match existing official ham messages; 1,896 target-1 rows remain unreviewed for urgency; 467 duplicate text rows across CSV | Do not bulk-add or convert spam labels into urgency labels |

The NUS dump was parsed as literals, never executed as SQL. Its country filter identifies 9,638 India/unknown-country rows, consistent with excluding that material from further candidate selection. Email country origin is not verified; a keyword filter is only a content screen, not a country guarantee.

## Enron sorting

The mutually exclusive automatic dispositions sum to all 517,401 rows:

| Disposition | Rows |
|---|---:|
| Exact normalized-body duplicate | 241,723 |
| Seen or reserved mailbox group | 114,568 |
| Format/body-length excluded | 60,830 |
| Raw message too large | 843 |
| India-related content flag | 492 |
| Known exposed/reserved body or Message-ID | 9 |
| Eligible, not yet semantically reviewed | 98,936 |

The 98,936 are an unlabeled candidate pool, **not new training examples**. A deterministic selection retained 270 candidates across 74 mailboxes: 180 action/time keyword matches, 60 action-only matches and 30 other messages. Cross-source family screening compared them with 410 prior representations and flagged four possible overlaps. Sixty full plain-text messages from 44 mailboxes were then read for AI review, with length and diversity constraints. The other 210 intake candidates were not semantically reviewed; this includes the four family-screen rejections.

## Completed AI review

| Decision | Messages |
|---|---:|
| urgent | 3 |
| non_urgent | 29 |
| unclear | 26 |
| Exclude: attachment names or headers only | 2 |
| Total fully read | 60 |

All supplied plain-text bodies in the 60-message selection were read, including quoted history. No attachments were opened and no links were followed. Current resolved replies override obsolete quoted requests. Optional promotions remain non-urgent even with urgent wording. Relative/calendar deadlines without a verified receipt anchor remain unclear. Explicit immediate/ASAP action requests support the three urgent decisions. General personal and work tasks are in scope, which is broader than the earlier SpamAssassin service-notice-only pilot.

The 58 provisional labels span work (28), personal (12), accounts (5), administration (4), services (3), marketing (3) and payments (3). There are **zero verified receipt times, zero new human-approved labels, zero training additions and zero final-test additions**. The 60 cases, including exclusions, are registered as development exposure. The reserved private nine were not read; the reserved public 60 were used only for automatic overlap checks, never displayed or semantically reviewed.

Credential/access details found in three cases were removed from the review export. Residual names, addresses and other identifiers still require privacy review. All body-containing outputs remain under ignored `data/private/msg_datasets_intake_20270101/`; they are not publication-cleared. No real message was used to generate synthetic training data. The frozen 2,400-row synthetic inventory and prior model results are unchanged.

## Local outputs and reproduction

- `data/private/msg_datasets_intake_20270101/enron_dispositions.csv`: metadata disposition for all Enron CSV rows.
- `data/private/msg_datasets_intake_20270101/enron_review_candidates.jsonl`: 270 automatically redacted candidates, not privacy-cleared.
- `data/private/msg_datasets_intake_20270101/semantic_review/reviewed_all.csv`: all 60 AI decisions, with reasons and provenance.
- The same review directory contains `urgent.csv`, `non_urgent.csv`, `unclear.csv`, `excluded.csv`, and the development exposure ledger.

```powershell
python src/audit_downloaded_message_sources.py --input-dir C:\Users\danie\Desktop\msg_datasets --out data/private/new_intake_directory
python src/resolve_nus_sql_overlap.py --sql C:\Users\danie\Desktop\msg_datasets\smsCorpus_en_2015.03.09_all.sql
python src/prepare_desktop_review.py --intake data/private/new_intake_directory
```

The intake needs earlier private source/exposure inputs and is not a public-only reproduction command. New directories preserve prior outputs. The recorder verifies the exact selected-file hash and requires the private human-readable AI decision file. Before any later independent evaluation selection, include the new development exposure ledger in its exclusions; this intake is a historical selection, not a certification that subsequent reruns are unseen.

A duplicate audit attempt was stopped after the first completed run was recovered. Its partial `_v2` directory/log is not authoritative; the outputs above are the completed run.

Evidence: [intake aggregate](../results/downloaded_message_sources_20270101.json), [SMS overlap resolution](../results/nus_sql_overlap_resolution.json), [AI review aggregate](../results/desktop_enron_ai_review_20270101.json). Full-source hashes, selected/reviewed hashes and runner hashes are recorded. No classifier was run on these new messages and no accuracy result is claimed.

## Decision

Use the 58 cases as provisional development material after privacy validation. The large download improves the pool but does not solve independent evaluation: only three of this enriched sample are urgent, and receipt evidence is absent. Prioritize fresh notifications with original timestamps for the final evaluation rather than counting duplicated corpora or forcing urgency labels. The 1,896 spam-labeled rows can later support a separately specified spam/urgency robustness study; they are not a substitute for real deadline-bearing notices.
