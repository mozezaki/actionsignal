# Public data for bill/payment urgency (16 December 2026)

> Historical source notes, preserved for provenance. The final task now uses urgent / non_urgent / unclear across broader notification domains. Do not apply the binary-label or source-status instructions below to the final experiment. Current source decisions and observed downloads are in [real_dataset_search.md](real_dataset_search.md), with the working plan in [ActionSignal_Final_Checklist.md](ActionSignal_Final_Checklist.md). Indian content is excluded from the current expansion; NotifAI is synthetic and cannot substitute for real evaluation.

Research question: Does targeted synthetic training improve urgent/non-urgent classification relative to equal-size general synthetic training, especially when deadlines and action requirements must be interpreted together?

These are candidate sources, not urgency-labeled gold datasets. The older nine-category pipeline is legacy and must not train on these files without a new binary-task training adapter.

## Sources and observed status

| Source | Origin and declared license | Local status |
|---|---|---|
| [Indian Payment SMS Corpus](https://github.com/skyaara/indian-payment-sms-dataset) | Synthetic rewrites; CC BY 4.0; credit SplitEasy contributors | Imported all 172 rows, 58 source families; 114 keyword-selected scope candidates, including 12 containing attention keywords; zero approved urgency labels |
| [FinEE](https://huggingface.co/datasets/Ranjit0034/finee-dataset) | Card claims 2,419 real + 100,000 synthetic + 50,100 multilingual synthetic rows; Apache 2.0 | Import adapter ready; download blocked by local DNS failure. Individual row provenance not verified |
| [NotifAI](https://huggingface.co/datasets/2796gauravc/notifai-notifications-en) | Origin and license not verified | Import adapter ready; download blocked. Quarantine from training/redistribution until license verified |

FinEE correction: earlier chat described the entire corpus as synthetic; the detailed source card claims mixed origin. Do not present mixed/unidentified rows as real evaluation evidence.

## Run

From the repository root, with Python 3.11+ (standard library only):

```powershell
python src/import_public_data.py --download --limit 1000
```

Without `--download`, the command only processes cached sources. It never calls a model API or spends API credits. HF downloads take the first N rows of a training split for schema inspection; this is not a representative random sample. Source test/validation splits are not consumed. Preserve cached snapshots and SHA-256 hashes; the viewer API may lag the repository revision. Cached files are reused. Existing review CSV files are never overwritten.

Outputs: `data/external/<source>/raw.json`, `normalized.jsonl`, `review.csv`, plus `data/external/import_summary.json`. These local datasets are Git-ignored. The Indian corpus's license, citation and source ledger are preserved beside its raw file. Its source JSON Git blob is pinned in the importer.

## Annotation and leakage rules

1. Urgent = explicit action within 48 hours, immediate overdue-payment demand, or consequence within 48 hours requiring action. This is our research policy, not a universal definition.
2. Non-urgent = confirmation, resolved event, explicitly no action, or action clearly later than 48 hours. Missing context is not automatically non-urgent. Unclear cases remain pending/review and are excluded from binary gold labels.
3. Preserve receipt timestamps when available. Transaction dates are not receipt dates. Do not invent timestamps for absolute-date deadlines.
4. Source priority/urgency/entity labels are not ground truth for our policy. Input uses message text only, not assistant responses or source annotation JSON. Reviewers label the actual message and document evidence.
5. Scope and attention keyword flags are retrieval aids only, with false positives and false negatives. Review excluded samples too. Known scam examples are excluded from this bill/payment experiment; urgency is not sender authentication.
6. Keep `variant_of` families together. Numeric-normalized hashes are candidate groups only; provider/template grouping and cross-source near-duplicate review must precede any train/test split. Never split 172 rows as if they were 172 independent templates.
7. All imported rows are development-only, pending human review, with `training_eligible=false`. No training export is implemented yet. Verify language and remove private identifiers before any redistribution. NotifAI remains on a license hold.
8. Use any accepted public base data identically in both experimental arms; vary only the general-versus-targeted generated component at equal size/class balance. Our private nine-message pilot is development data, not a frozen test set. Collect a separate real test set.

## Limitations

The current 114 candidates and 12 attention matches are not counts of non-urgent or urgent examples. These sources may still lack genuine urgent notices. No model improvement, training result or test accuracy is claimed.
