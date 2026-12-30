# Fact extraction plus a deterministic urgency policy

This exploratory ablation uses the same pinned Qwen3-4B checkpoint and the same
36 previously seen development messages as the direct classification experiment.
It tests an alternative decision method; it is not another model family or a
final independent test.

## Results and tradeoff

| Method | Correct | Macro-F1 | Urgent misses / 6 | False urgent alerts | Invalid outputs | Mean model generation |
|---|---:|---:|---:|---:|---:|---:|
| Direct zero-shot | 17/36 | 0.3298 | 3 | 8 | 0 | 0.333s |
| Direct three-shot | 24/36 | 0.6103 | 3 | 4 | 0 | 0.426s |
| Extract facts, apply rule; zero-shot | 24/36 | 0.6421 | 3 | 1 | 3 | 2.915s |

Extraction reduced false urgent alerts in this sample but did not improve urgent
recall. It was approximately8.7 times slower than direct zero-shot generation.
All three invalid extractions count as incorrect predictions in the denominator.
The evidence does not establish that extraction is superior to three-shot
classification: both get24 messages right, and their paired uncertainty interval
includes differences in either direction.

## Method

Qwen returns action status, an optional timezone-aware deadline, explicit
immediacy, contradiction status and literal evidence spans. The host supplies
the original receipt timestamp; the model cannot change it. No urgency label is
requested from the extractor. The existing action_policy.py decides the label.

The fixed rule treats optional/resolved/no-action notices as non-urgent. Required
immediate action is urgent; otherwise a known deadline within48 hours is urgent,
a later deadline is non-urgent, and missing/conflicting/past timing is unclear.
The existing implementation gives no-action/optional/resolved precedence over
the contradiction flag; this experimental precedence remains part of the policy
to freeze before final evaluation, not an independently validated fact.

Relative dates use receipt time. For a clear today/tomorrow deadline without a
clock time, the prompt uses23:59:59 in the receipt offset. This is an explicit
operational convention, not a timestamp known from the original sender. Date
interpretation and daylight-saving offsets can still be wrong.

Both runs use greedy decoding, bfloat16 and the same pinned model. Extraction
allows320 generated tokens instead of64 because it returns multiple fields.
This is a system-level ablation: schema, prompt and output budget change along
with the decision method. No examples are supplied to extraction. No prompts
were revised or failed outputs retried after inspecting this run's results.

## Extraction quality accounting

Of36 outputs,33 passed structural checks. Two had evidence that was not a literal
substring and one had inconsistent deadline/evidence fields. These failures
remain invalid, rather than being silently repaired or mapped to unclear.

Literal evidence is a useful guard, but a quoted phrase can still be irrelevant
or misinterpreted. There are no human field-level gold annotations for these
messages, so semantic extraction accuracy and the precise attribution of each
classification error to extraction versus policy remain unmeasured. The private
raw responses/facts are saved for that later audit.

## Descriptive uncertainty

The paired bootstrap resamples whole existing template families with replacement,
using the same sampled rows for both systems. It uses5,000 draws, seed42,
35 supplied families and a fixed three-class macro-F1. Four draws omit at least
one class; these are retained with the documented zero-F1 absent-class convention.

| Difference in macro-F1 | Observed | 95% percentile interval |
|---|---:|---:|
| Three-shot minus direct zero-shot | +0.2805 | [0.1312, 0.4012] |
| Extraction minus direct zero-shot | +0.3123 | [0.1024, 0.4977] |
| Extraction minus three-shot | +0.0318 | [-0.1915, 0.2586] |

These are conditional resampling intervals for an already-seen development
sample and its supplied grouping. They are not training-seed variability,
proof of independent families or a substitute for the locked final evaluation.
The large interval for extraction versus three-shot is a reason to retain both
methods for validation rather than announce a winner.

## Reproduction and artifacts

```powershell
.\.venv\Scripts\python.exe src\evaluate_extraction_development.py --training-reference data\generated\urgency_realistic_pilot_reviewed_v1\general.jsonl --dev data\private\development36_adjudicated_v1.jsonl --run runs\private\qwen3_extraction_development_v1
.\.venv\Scripts\python.exe src\summarize_extraction_ablation.py
```

The training-reference input is used only for approved-data and overlap checks;
it supplies no few-shot examples. Use a fresh run directory and preserve prior
outputs. The summary also requires the saved direct Qwen runs documented in
legacy_model_comparison.md.

results/extraction_development_ablation.json contains aggregate metrics, the
fixed extraction prompt, model/code/policy/input hashes and bootstrap settings.
Private messages, evidence spans, raw responses and per-message predictions
remain local. Generation latency includes first-call warmup and excludes model
loading/tokenization; it is not an end-to-end application benchmark. Peak GPU
allocation was8.34GB on RTX5070Ti.

Eight extraction tests cover schema/evidence/timestamp guards. Six bootstrap
tests cover pairing, whole-family sampling, invalid outputs and reproducibility.
