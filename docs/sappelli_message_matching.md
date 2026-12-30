# Enron annotation-to-message matching

The [annotation source](https://cs.ru.nl/~msappelli/data/) specifies numeric IDs from the maintainer's Enron MySQL release. The maintainer's current [Enron page](https://www.ah-ruhe.de/enron-email-data/) documents `mid`, original mailserver Message-ID, body and folder fields. It warns that the R export can truncate bodies; this intake uses the SQL release instead.

Downloaded178,317,104 bytes from the maintainer over HTTPS, with SHA-256 `5e815af345a3207140c20ed010c1c0e89d739fa8173ab616268c47a438f54f6a`. The gzip stream was read to completion. No SQL was executed: a strict string/integer/NULL parser read only the expected seven-column message table.

The dump contains252,759 message rows across529 insert blocks. All112 selected annotation IDs matched message rows, with112 distinct normalized bodies. Body lengths range from26 to7,496 characters. Exact numeric lookup establishes which SQL rows the annotations refer to; it does not make their response-expectation categories equivalent to our urgency labels.

## Cross-release and overlap check

We searched the pinned, incomplete CMU2015 archive prefix by exact mailserver Message-ID. This prefix covers314,027 file members and is explicitly not the entire corpus.

| Gate | Outcome |
|---|---:|
| Selected SQL message IDs | 112 |
| IDs with a CMU copy passing current body-length/format intake | 53 |
| No eligible copy in the available prefix | 59 |
| Cross-release normalized-body difference among the53 | 45 |
| Matching bodies, but seen/reserved mailbox | 8 |
| Fresh review candidates passing every conservative gate | 0 |

There were57 matching archive copies; four failed the current format/length parser. Absence from this incomplete prefix does not show that an email was deleted. A changed body does not establish fabrication or corruption; releases may differ in cleaning and redaction. Those differences were not manually adjudicated, and no old annotation was transferred onto a changed message body.

All112 SQL-source rows remain a separate local unreviewed pool. None entered training, generation, validation, test or a new human-review batch. The existing60 reserved human-review candidates are unchanged. Automated comparisons used their text only for overlap detection, without displaying it or sending it to a model. The original nine private holdout bodies were not read.

## Reproduction

1. Download the maintainer's [SQL gzip](https://www.ah-ruhe.de/pub/R/data/enron-mysqldump_v5.sql.gz), verify the above hash, and place it at `data/external/enron_mysql_audit_v1/source.sql.gz`. Its local `manifest.json` records `url`, `bytes`, `sha256` and disabled training/generation flags.
2. Obtain and verify the annotation CSV as documented in [the source audit](real_source_followup.md).
3. Run `python src/match_sappelli_enron.py` against fresh output paths. It verifies the archive hash, refuses overwrite, keeps bodies local and publishes only aggregate results.
4. `python src/crosscheck_sappelli_cmu.py` requires the exact cached CMU prefix and local exposure/reservation manifests. It is a local audit command, not externally reproducible without those inputs. Output is `results/sappelli_cmu_crosscheck.json`; exact source mapping aggregates are in `results/sappelli_message_matching.json`.

The codebook's numeric time-sensitivity categories remain unverified. The open-paper repository returned an interactive access challenge; no browser automation or challenge bypass was attempted. The original maintainer URL redirected to HTTP; the independently verified current maintainer page and SQL file were retrieved directly over HTTPS instead.

Next options are a separate scope/privacy review of the SQL-source pool, or comparison against a complete current CMU archive if access becomes available. Either path still needs current-policy human labels and family checks. Do not add112 to the accepted real-evaluation count.

## Subsequent development-only scope review

A separate overlap-screened13-message SQL-source sample was reviewed by the assistant:4 provisional non-urgent,6 unclear,3 holds and0 urgent. This does not promote any candidate to evaluation or transfer source labels. See [the scope review](sappelli_scope_review.md); the rest of the112-message pool remains semantically unreviewed.
