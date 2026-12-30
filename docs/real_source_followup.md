# Real-source follow-up, 30 December 2026

Current update:all112 selected annotation IDs now match message rows in the maintainer's SQL release. A conservative newer-CMU cross-check yields53 eligible ID matches,45 changed bodies and8 seen/reserved-mailbox cases; zero fresh evaluation candidates passed every gate. See [the matching audit](sappelli_message_matching.md). Earlier mapping-pending notes below describe the initial intake.

## Useful new annotation lead: Sappelli et al.

The [researchers' source page](https://cs.ru.nl/~msappelli/data/) provides two annotators' Enron email act, response expectation, task count and task time-sensitivity annotations. These use a different taxonomy from ActionSignal. The [paper](https://doi.org/10.1016/j.ins.2016.03.002) is relevant prior work on intent/task-based email prioritization.

Downloaded the linked `AllDataENRON-transposed-final.csv`:370,266 bytes, SHA-256 `2b90354a06295510ff69b6184fb9e4ea718b45257f18bf0b1499b17ee868a0b9`. The raw annotation file stays local. `src/audit_sappelli_annotations.py` produces the text-free `results/sappelli_annotation_audit.json`.

| Audit item | Observed |
|---|---:|
| Source rows | 1,145 |
| Distinct numeric email IDs | 1,120 |
| IDs repeated in multiple rows | 13 |
| Rows affected by repeated IDs | 38 |
| Rows with non-repeated IDs | 1,107 |
| Non-repeated IDs marked immediate reply by both annotators | 112 |
| New accepted message bodies / ActionSignal labels | 0 / 0 |

The112 are a possible retrieval stratum, not112 urgent examples. The CSV contains annotations and task descriptions, not complete messages or verified receipt timestamps. IDs refer to the Enron MySQL release, while our local corpus uses CMU archive paths. No trusted mapping has been established. Do not fuzzy-match task descriptions and silently treat those guesses as original emails. Enron remains the same underlying source, not a second independent population.

Among non-repeated IDs,1,077 rows have valid response-expectation annotations from both raters;488 match exactly. This describes that source field, not agreement on our urgency policy. Some task-count cells contain comments instead of numbers; they remain invalid rather than being converted to zero. Time-sensitivity codes1–4 remain uninterpreted until their original codebook is verified. Repeated IDs are excluded from the potential retrieval stratum without deleting original rows.

Python's initial HTTPS request failed certificate-chain validation. A normal Windows `Invoke-WebRequest` succeeded without disabling certificate validation. The source site's linked MySQL information page and an open-paper repository were unavailable through the web tool. No access control was bypassed, author contacted or paid access purchased.

Next prerequisite: verify the time-sensitivity codebook and recover an authoritative MySQL-ID-to-message mapping. Then screen matched messages against existing exposed/reserved families before considering human review. Do not add these counts to accepted real data, training or generation prompts.

## Additional candidates checked

| Source | Decision and evidence |
|---|---|
| [AmI2019 notification logs](https://github.com/komis1/ami2019-notifications) | Documented229,792 events from44 users. Schema contains app, timing, device and location fields, but no message-body field. Not a text-classification source. |
| [CMU RADAR action-item dataset](https://www.cs.cmu.edu/~pbennett/action-item-dataset.html) |744 emails, but words are replaced by random strings and dates/header metadata removed. Unsuitable for semantic urgency/deadline extraction. No attempt to reverse anonymization. |
| [Mobile Text Dataset](https://digitalcommons.mtu.edu/mobiletext/1/) | Publisher describes forum/blog sentences and text-entry resources. Mobile-written text is not necessarily an incoming notification. Not downloaded or counted as real notification data. |
| [CTA of Push](https://empushy.github.io/nldb22/) | Genuine notification research; inspected page gives label counts and ontology resources. No downloadable full corpus verified on that page. CTA categories are not required-action urgency labels. |
| [FinEE](https://huggingface.co/datasets/Ranjit0034/finee-dataset/blob/main/README.md?code=true) | Card distinguishes2,419 real Indian bank samples and150,100 synthetic samples. Does not satisfy our preference to avoid Indian banking content; no core-data promotion. |

The search has not verified a free, usable naturally received Hebrew notification corpus. A commercial Hebrew SMS listing is a lead only: availability, provenance and terms remain unverified, and no purchase was initiated. Existing NUS/Enron pools plus consented redacted Hebrew notices remain the practical route. Public annotations do not remove the need to review scope, privacy, timestamps and source families.

## Related-work implication

[PersoNo](https://jyzheng.com/assets/pdf/PersoNo.pdf) studies personalized mixed-reality notification urgency with18 participants, using198 selected text items and contextual sender placeholders. Its operational urgent threshold is a reply within30 seconds. It is relevant recent LLM-based notification work, but its personalization task and labels are different from our required-action48-hour policy. Its reported accuracy is not a directly comparable baseline. The cited Mobile Text release describes forum/blog text, so simulated notification instances must not be counted as newly collected natural phone notices.

ActionSignal's contribution must remain the controlled bilingual augmentation and extraction-policy comparison, with an explicit unclear class and honest real-data limitations—not being the first notification urgency classifier.
