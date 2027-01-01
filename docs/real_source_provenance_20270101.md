# Source provenance and release checks

Checked 1 January 2027. These checks document source claims and local evidence; they do not grant redistribution permission.

## Enron

The [CMU publisher page](https://www.cs.cmu.edu/~enron/) describes roughly half a million emails from about 150 users. It distributes the collection for email research, notes privacy-related removals, and requests use of the May 2015 release rather than older versions. It also reports authorship/authenticity concerns; ActionSignal does not independently verify individual authorship.

The user's CSV has 517,401 records. A path-only comparison against the publisher's [30 listed removals](https://www.cs.cmu.edu/~enron/DELETIONS.txt) found zero matches in the CSV, the 270-row shortlist, and the new 3,000-row mixed-source pool. This does **not** prove release equivalence: copied messages may have different paths, and the CSV's original download attribution remains unverified. The original download is preserved. See [local audit evidence](../results/enron_publisher_withdrawal_check.json).

The publisher's research distribution and privacy notice were not treated as a blanket license to republish message bodies. Private analysis and aggregate publication remain separate from a future redistribution decision.

## NUS SMS

The [publisher-maintained repository](https://github.com/kite1988/nus-sms-corpus) identifies its English SQL and XML files as the 9 March 2015 release, each containing 55,835 messages. It requests citation of Tao Chen and Min-Yen Kan (2013), *Creating a Live, Public Short Message Service Corpus: The NUS SMS Corpus*, Language Resources and Evaluation 47(2), 299–355. It also requests a notification from users of the corpus; no message was sent on Daniel's behalf.

Local SQL/XML overlap was already checked: all 55,835 records match when six XML-forbidden control-character differences are accounted for. The SQL download is not an additional independent corpus. Selection excludes India/unknown country metadata and flagged Indian-content terms, but this does not verify every message's origin. The repository page did not establish an explicit redistribution license for our derived message exports.

## Interpretation

“Real-source” distinguishes collected SMS/email from authored synthetic examples. It does not mean modern, representative, correctly labeled, privacy-cleared, or independently verified. Both corpora are historical English material and may appear in model pretraining. They do not supply native Hebrew coverage or automatically verified mailbox receipt timestamps. Publication is limited to code, fictional synthetic material, and aggregate results.
