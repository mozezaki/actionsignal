# Three model families: historical development comparison

Follow-up: see [the extraction-plus-policy ablation](extraction_development_ablation.md)
for an additional Qwen system variant and descriptive paired uncertainty estimates.

The project now has executed comparisons for TF-IDF/logistic regression,
GLiClass with actual full-weight fine-tuning, and Qwen3-4B with zero/three-shot
prompts. These experiments use the 36 previously seen development messages.
They do not complete the planned larger-data, independent final evaluation.

## Results on the same 36 messages

| System | Correct | Macro-F1 |
|---|---:|---:|
| Always non-urgent reference | 19/36 | 0.2303 |
| TF-IDF, general training | 16/36 | 0.4316 |
| TF-IDF, targeted training | 14/36 | 0.3443 |
| GLiClass pretrained | 22/36 | 0.4602 |
| GLiClass, general fine-tuning | 17/36 | 0.4593 |
| GLiClass, targeted fine-tuning | 14/36 | 0.3978 |
| Qwen3-4B, zero-shot | 17/36 | 0.3298 |
| Qwen3-4B, three-shot | 24/36 | 0.6103 |

Qwen three-shot has the highest observed macro-F1 in this small comparison.
It still misses 3 of 6 urgent messages and raises 4 false urgent alerts.
Zero-shot Qwen misses the same 3 urgent messages and raises 8 false alerts.
The improvement therefore does not establish better urgent recall: much of it
comes from recognizing unclear messages (6/11 instead of 0/11).

No targeted-training benefit appears in either trained model family. Preserve
these negative results when assessing the new matched corpus.

## Comparable conditions and limitations

- Same 36 rows, gold labels and receipt/subject/body fields across systems.
  The aggregator checks IDs, labels and source hashes before publishing scores.
- The two supervised arms each use 15 previously reviewed synthetic examples.
  GLiClass uses seed42 and five fixed epochs. See the separate training report.
- Qwen uses the pinned Qwen/Qwen3-4B-Instruct-2507 revision in final_models.json,
  greedy decoding, at most64 generated tokens and no input truncation.
- Few-shot uses the first approved general-training example of each class,
  fixed before this run. All three are Hebrew. The same examples are used for
  every target; no real development or reserved test message becomes an example.
- Both Qwen variants use the same explicit48-hour policy. This operational
  prompt includes edge-case decisions whose final annotation policy is still
  pending review; it does not retrospectively change historical gold labels.
- Both variants returned36 valid JSON labels. Invalid outputs would count as
  errors, not disappear from the denominator.
- Batch1 Qwen model-generation means were0.333s zero-shot and0.426s three-shot;
  peak allocated memory was8.22GB and8.50GB respectively on RTX5070Ti.
  This includes first-call warmup and excludes model loading/tokenization.
  It is not an end-to-end application latency benchmark.
- One training seed, tiny arms and an already-seen development set limit all
  conclusions. No statistical significance or independent test claim is made.
- The27 Hebrew/9 English slices are descriptive; an absent class receives
  zero F1 in the fixed three-class macro average. Check class counts before
  interpreting a language comparison.

The aggregate artifact results/legacy_model_comparison.json includes per-class
metrics, urgent false positives/negatives, confusion matrices, language slices,
configuration hashes and runtime measurements. It contains no email bodies,
subjects or message-level predictions. Exact private-data reproduction requires
the authorized local development files, which are not redistributed.

## Reproduction

Install the locked model environment. Run the two GLiClass commands documented
in gliclass_development_pilot.md, then:

```powershell
.\.venv\Scripts\python.exe src\train_urgency.py --train data\generated\urgency_realistic_pilot_reviewed_v1\general.jsonl --eval data\private\development36_adjudicated_v1.jsonl --out runs\private\tfidf_legacy_general_seed42.json
.\.venv\Scripts\python.exe src\train_urgency.py --train data\generated\urgency_realistic_pilot_reviewed_v1\targeted.jsonl --eval data\private\development36_adjudicated_v1.jsonl --out runs\private\tfidf_legacy_targeted_seed42.json
.\.venv\Scripts\python.exe src\evaluate_qwen_development.py --examples data\generated\urgency_realistic_pilot_reviewed_v1\general.jsonl --dev data\private\development36_adjudicated_v1.jsonl --run runs\private\qwen3_legacy_development_v1
.\.venv\Scripts\python.exe src\summarize_development_comparison.py
```

The Qwen run directory must be new. Preserve the saved outputs before rerunning
baseline commands because the historical baseline CLI overwrites its output path.
The Qwen runner uses the training loader's reserved-data/overlap guards. Four new
fixture tests cover strict output parsing, fixed example selection and prevention
of target-gold-label leakage into the prompt.
