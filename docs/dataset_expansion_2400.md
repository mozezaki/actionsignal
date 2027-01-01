# January1 data expansion and delegated email review

The new synthetic inventory now contains **2,400 training rows**, up from312. All99 supplied redacted email candidates have received assistant semantic review. No independent final evaluation has been completed.

## Synthetic inventory

| Dimension | General arm | Targeted arm | Total |
|---|---:|---:|---:|
| Rows | 1,200 | 1,200 | 2,400 |
| Urgent | 400 | 400 | 800 |
| Non-urgent | 400 | 400 | 800 |
| Unclear | 400 | 400 | 800 |
| Hebrew | 600 | 600 | 1,200 |
| English | 600 | 600 | 1,200 |
| Each of five domains | 240 | 240 | 480 |

The earlier312 rows remain byte-identical. The additional2,088 rows fill the remaining generation specifications. Frozen arm files duplicate the source inventory for training and must not be counted as additional messages. Historical210 and raw NotifAI imports remain excluded.

### Generation and review method

The assistant authored50 bilingual fictional task definitions and controlled rendering branches. General triplets use different task definitions; targeted triplets retain the same task while changing action status or timing. Each arm has1,044 new rows produced by the same process. This is **programmatic template instantiation**, not a new run of an external LLM and not2,088 independent situations. The assistant reviewed the bank and rules; individual outputs received exhaustive automated checks. Metadata explicitly says `individually_semantically_reviewed=false` for the additions. No human approval is claimed.

Cases cover absolute and relative deadlines, inclusive48-hour urgency, explicit immediate action, optional short-lived offers, resolved requests, automatic handling, absent deadlines, unknown request status, missing receipt time and conflicting cutoffs. Dates are fictional. Known real emails and reserved diagnostics were not generation inputs. The generator reads only the historical synthetic batches and specification file.

### Quality and limitations

Every new row passes deterministic policy agreement, evidence-substring, receipt consistency, UTF-8/Hebrew, provenance and balance checks. All2,400 have unique IDs and exact-normalized bodies. Mean body length is171.6 characters in general versus170.7 in targeted.

Removing numeric variation leaves1,454 distinct bodies:1,754 rows belong to808 repeated groups. Character5-gram TF-IDF cosine at least0.90 flags1,356 candidate pairs involving1,853 rows. This is substantial template reuse, intentionally retained and reported. The new bank has50 shared bilingual task-family IDs. Do not randomly split these rows and claim an independent synthetic test. The rows are training-only; real evaluation determines whether expansion helps. Explicit phrasing can create shortcuts, and volume alone is not novelty.

`annotation_status=ai_reviewed` retains training-loader compatibility, but `qa_status`, `review_coverage` and `individually_semantically_reviewed` specify the limited review accurately. An independent second-annotator audit remains unmet. No final data-quality or evaluation gate is silently marked complete.

## Real email review

| Assistant decision | Rows |
|---|---:|
| Urgent | 7 |
| Non-urgent | 43 |
| Unclear | 43 |
| Policy hold | 6 |

Of99 original suggestions,87 were retained,6 revised and6 held. Holds concern schedule changes without explicit required action under the unresolved cancellation policy. Some changes downgrade confident timing labels when deadline timezones are not established. AI review is delegated annotation, not independent human gold. Existing cross-source overlap remains;99 is not a count of99 new independent messages.

All supplied representations were read, but original mailbox bodies, receipt timestamps and authenticity were not independently verified. All99 are now recorded as assistant-exposed. Their text, detailed decisions and exposure ledger stay private. They remain ineligible for training/generation and are not an approved final test. Public aggregate: `results/real_email_ai_review_20270101.json`.

## Reproduction

Run from the repository with its Python environment:

```powershell
python src/expand_synthetic_2400.py
python src/audit_new_synthetic_inventory.py
python src/audit_synthetic2400.py
python -m unittest discover -s tests -p test_synthetic2400.py -v
```

Frozen training inputs: `data/synthetic/matched2400_v1/general.jsonl` and `targeted.jsonl`. These are saved locally; a fresh checkout regenerates them with the first command above, without downloading anything or reading private data. CI regenerates and checks the bundle before tests. Source hashes and generator hash: `results/synthetic2400_manifest.json`. Repetition report: `results/synthetic2400_quality.json`.

The matched 1,200-per-arm comparison is complete: six GLiClass fine-tunes and six TF-IDF fits, all on the existing 36-row development set. GLiClass mean macro-F1 was 0.423 general / 0.411 targeted, below its historical 156-per-arm means. TF-IDF reached 0.391 / 0.411, above its 156-per-arm means. The expanded corpus therefore does not establish an overall improvement or a consistent contrastive-data advantage. See [the full comparison](matched1200_model_comparison.md). Independent real evaluation remains pending; preserve negative evidence and do not tune against a purported final test.
