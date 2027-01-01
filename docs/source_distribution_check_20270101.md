# Source distribution and attribution check

Checked 1 January 2027 against the original distribution pages. This is a record of source statements and unresolved provenance, not a new authorization to redistribute message bodies.

| Source | Primary evidence | Project handling |
|---|---|---|
| NUS SMS | The [authors' repository](https://github.com/kite1988/nus-sms-corpus) identifies the 9 March 2015 release and 55,835 English messages in both SQL and XML. It requests citation of Chen and Kan (2013). No standalone license file is shown in the inspected root listing. | Cite the paper and release. Do not invent a CC0 or MIT text license. The supplied SQL is linked to the existing XML by the local overlap audit, not merely by its filename. |
| Enron | The [CMU distribution page](https://www.cs.cmu.edu/~enron/) describes about 0.5 million messages, a 7 May 2015 release, removed messages and privacy considerations. It distributes the corpus for research and requests replacement or correction of older versions. | The supplied CSV's exact download URL and release mapping remain unverified. Row count and mailbox structure do not establish that it incorporates the latest removals. Keep message bodies private and retain this limitation. |
| SpamAssassin | The [official corpus readme](https://spamassassin.apache.org/old/publiccorpus/readme.html) says message-text copyright stays with the original senders, describes the public/contributed origins, and warns against sending corpus messages through live mail systems. | The Apache software license must not be substituted for the messages' rights. Continue offline handling. The local audit matches all 3,900 target-0 CSV rows to official ham; the complete CSV's original download source and spam mapping remain unresolved. |

NUS citation: Tao Chen and Min-Yen Kan (2013), *Creating a Live, Public Short Message Service Corpus: The NUS SMS Corpus*, Language Resources and Evaluation 47(2), 299–355. DOI: [10.1007/s10579-012-9197-9](https://doi.org/10.1007/s10579-012-9197-9).

The CMU page also now flags corpus authenticity/integrity concerns. This project does not establish the truth of historical email contents or authenticate their authors. Urgency classification concerns the supplied text under a stated policy; historical public-source material remains a limited proxy for current notifications.

## Local identity evidence

The [intake manifest](../results/downloaded_message_sources_20270101.json) records hashes of the user-supplied CSV/SQL files and duplicate ZIP. The [NUS reconciliation](../results/nus_sql_overlap_resolution.json) accounts for six XML control-character differences. These checks establish local correspondence, not unrestricted redistribution rights or verified receipt timestamps.

The public repository contains code, aggregate results and authored synthetic examples. This check does not change any real row's training, generation, public-release or final-test approval flag. No authors or dataset maintainers were contacted. Exact third-party CSV release attribution and redistribution review remain open checklist items.
