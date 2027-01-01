# Real-evaluation readiness: exposure update

The earlier 38 human decisions cannot be counted as 38 new independent test examples. On 1 January, an automated cross-check compared them with 142 already exposed representations: 36 historical development messages, 7 additional AI-reviewed messages, and all 99 assistant-reviewed Dot emails.

| Human label | Original decisions | Potentially linked to seen material | Not flagged by this check |
|---|---:|---:|---:|
| urgent | 1 | 0 | 1 |
| non_urgent | 36 | 4 | 32 |
| unclear | 1 | 1 | 0 |
| Total | 38 | 5 | 33 |

These are conservative subject, masked-text and character-similarity suggestions. They can overgroup unrelated messages and miss other overlap. The five links are not confirmed duplicates; the remaining 33 are not certified independent. One message still has an encoding-damage flag. No original label was changed, no test split was assigned, and neither the nine private reserved candidates nor the 60 public reserved candidates was read by this check.

This audit does not replace semantic family adjudication, privacy review or receipt verification. It also does not cover every public-source collection. Later AI exposure must be tracked even when human decisions were supplied earlier.

The practical conclusion is a class-coverage gap: even the unflagged subset contains only one urgent message and no unclear messages. More distinct real examples are needed before a three-class final evaluation can support strong claims. Do not repair this shortage by changing labels, counting duplicates, or treating synthetic examples as real.

Evidence: [aggregate report](../results/recent_review_exposure_20270101.json). Reproduce locally with `python src/audit_recent_review_exposure.py` when the four named private inputs are available; the script refuses to overwrite its audit directory. Public reproduction is limited to the aggregate evidence because message bodies and candidate links remain private.

Daniel's downloads were found in `Desktop/msg_datasets`. The Enron shortlist now has 266 full-text assistant reviews: 255 provisional labels, 10 exclusions and one hold, plus four family-screen exclusions. A separate 3,000-row real-source pool yielded 2,565 filtered representatives. Only 213 of their labels have explicit full-text assistant review; 2,352 remain local-model suggestions. The 120-case audit found 76.5% two-AI label agreement among jointly retained cases. All 42 urgent labels in the filtered export received assistant full-text review. These are development annotations, not an independent final test. See the [expansion report](real_scale_expansion_20270101.md).

The SMS download duplicates the existing NUS collection; all 3,900 ham rows in the SpamAssassin CSV match previously downloaded official files. The larger raw inventory resolves the numerical shortage but does not resolve annotation quality, native Hebrew coverage, receipt verification, privacy, or final-split independence.
