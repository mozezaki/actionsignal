# Qwen extension of the 594-message agreement comparison

This amendment was frozen after observing the twelve TF-IDF/GLiClass runs and before new Qwen predictions. It reuses the exact 594 AI references and 135 conservative groups. It is exploratory, not independent human-gold evaluation. The original twelve-run plan and results remain unchanged.

| Variant | Model | Examples | Output limit |
|---|---|---:|---:|
| Direct zero-shot | Qwen3-4B-Instruct-2507 | 0 | 64 tokens |
| Direct three-shot | Qwen3-4B-Instruct-2507 | 3 fixed historical synthetic examples | 64 tokens |
| Extraction plus policy | Qwen3-4B-Instruct-2507 | 0 | 320 tokens |
| Newer-model zero-shot | Qwen3.5-4B | 0 | 64 tokens |

Reuse the historical direct prompt, extraction prompt, parser, policy and three examples unchanged. All three examples are Hebrew; the reference set is historical English. Do not choose replacement examples or tune prompts using the expanded outcomes. The pinned local revisions, exact code and input hashes, prompts and options are recorded in the [frozen plan](../results/qwen_expanded_agreement_plan.json).

Run locally with bfloat16, batch one, seed 42, greedy generation, thinking disabled, and at most 8,192 input tokens with no silent truncation. No external API or paid cloud is used. Record five warm-up rows, generation latency excluding loading/tokenization, peak allocated GPU memory, input/output token counts and invalid outputs. Extraction uses a larger output budget; report the cost difference explicitly.

Before expanded scoring, each Qwen3 condition must reproduce all 36 historical control labels. Qwen3.5 has no corresponding historical classifier control; do not claim otherwise. Its pinned revision and matching zero-shot prompt provide the declared model-version comparison. Incomplete runs may resume only from an unchanged saved prefix and matching contract, without reclassifying earlier rows.

References, explanations and group IDs are not model inputs. Outputs are strictly parsed; malformed labels, nonliteral evidence and extraction validation failures count as invalid errors. No repair or retry is performed to improve scores. Receipt timestamps remain the original unknown values. This is label/fact inference, not generation of synthetic training messages.

Report all four variants on the same 594 rows and all class supports, metrics and invalid counts. Use the existing 5,000 paired group-bootstrap resamples, seed 42, for three-shot minus zero-shot, extraction minus three-shot, Qwen3.5 zero-shot minus Qwen3 zero-shot, and three-shot minus each of the six GLiClass checkpoints. Report descriptive intervals with no multiplicity-corrected significance claim. Do not select the best GLiClass seed for comparison.

**Annotation dependence:** Qwen3.5 screened the original source pool, and some unchanged assistant-reviewed labels may reflect that screening. A high Qwen3.5 agreement score cannot establish independent annotation correctness. Historical public messages may also occur in model pretraining. Human review, native Hebrew coverage and the independent final-evaluation gate remain open.

```powershell
python src/run_qwen_expanded_agreement.py --plan-only
python src/run_qwen_expanded_agreement.py --variant qwen3_zero --run-root runs/private/qwen_expanded_agreement_v1 --allow-ai-reference-agreement
```

Run the same command with `qwen3_three`, `qwen3_extract`, and `qwen35_zero`. Existing completed runs cannot be overwritten. Add `--resume` only after inspecting an interrupted run. Private references, raw responses and extracted evidence remain local; only aggregates are public.
