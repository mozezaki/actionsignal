# Why extraction rejected so many outputs

The fixed extraction-plus-policy comparison rejected 126 of 594 outputs. A **post-hoc audit** found 122 quote mismatches: 93 matched after whitespace normalization alone, four required Unicode/case normalization, and 25 still did not match. These categories describe strings, not semantic correctness. A mismatch may reflect paraphrase or partial quotation; it is not automatically evidence of hallucination.

## Separate exploratory intervention

After that audit, a local contract fixed a narrow replay: collapse whitespace runs and strip edges in each evidence quote and in the subject/body separately. Preserve case, other characters, source-field boundaries, extracted dates, action status, receipt metadata and every other validation rule. The contract was saved before replay scoring, but **after seeing the original results**; this is not an independently preregistered comparison.

No model was rerun. Original responses, predictions, reference labels, prompts and trained checkpoints remain unchanged. The replay uses the same 594 development-exposed AI references and 135 conservative groups. All 468 previously valid predictions were required to remain identical and did.

| Measure | Frozen strict parser | Post-hoc whitespace parser |
|---|---:|---:|
| Macro-F1 agreement | 0.602 | 0.671 |
| Urgent recall | 0.540 | 0.701 |
| Unclear recall | 0.291 | 0.441 |
| Invalid outputs | 126 | 40 |
| Formerly valid predictions changed | — | 0 |

Of 93 whitespace-matching cases, 86 became valid; seven exposed additional validation errors. Of those 86 newly accepted predictions, 54 agree with the AI reference and 32 do not. A valid quote is not a guarantee of a correct decision. Remaining failures are 29 nonliteral-evidence cases, seven deadline-evidence mismatches, two immediate-evidence mismatches and two invalid deadlines.

Macro-F1 agreement changes by +0.070; the paired 5,000-resample group-bootstrap 95% percentile interval is [+0.040, +0.101], seed 42. This interval is conditional on AI references and the observed sample. It does not correct annotation bias, adaptive method choice, historical-source exposure or limited language coverage. Do not describe the replay as an independent win over the other models. It introduces no new generation latency measurement.

**Engineering conclusion:** exact whitespace matching was a substantial source of failures. A whitespace-tolerant evidence validator is worth testing prospectively, but semantic action/timing errors and 40 invalid outputs remain. Keep the original strict score in the main fixed-protocol comparison; show this replay as a separately labeled improvement cycle.

## Reproduction

```powershell
python src/audit_qwen_extraction_failures.py --predictions runs/private/qwen_expanded_agreement_v1/qwen3_extract/predictions.jsonl --references data/private/expanded_ai_agreement_v1/references.jsonl --out results/qwen_extraction_quote_audit.json
python src/evaluate_whitespace_parser_ablation.py --plan-only
python src/evaluate_whitespace_parser_ablation.py --run
python src/check_whitespace_ablation.py
```

The first three commands require the authorized private inputs and refuse to overwrite completed artifacts. The last command validates public aggregates without private messages or model loading. Nine authored-fixture tests cover whitespace, case, Unicode, paraphrase, cross-field matching, malformed inputs and unchanged receipt metadata. Original source bodies and extracted quotes stay private.

Evidence: [format audit](../results/qwen_extraction_quote_audit.json), [post-hoc contract](../results/qwen_whitespace_parser_plan.json), [replay results](../results/qwen_whitespace_parser_ablation.json), [original comparison](qwen_expanded_agreement_results.md).
