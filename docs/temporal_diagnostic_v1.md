# Deadline diagnostic: preliminary model failure

This is a synthetic development diagnostic, not a real-message test. The assistant authored four fictional situations (two Hebrew, two English), each with six variants. It was designed after observing weaknesses in development experiments, before running these diagnostic predictions. Labels come from the project's formal policy and are not independent human gold.

The first four variants use the exact same subject and body. Only receipt time changes: 49 hours, 48 hours, 47 hours before an explicit deadline, or unknown. Expected labels are non-urgent, urgent, urgent and unclear. The remaining variants test optional participation with an urgency-word decoy and a completed action. All dates include the year, clock and timezone. This is easier and narrower than ambiguous natural messages.

The 24 rows contain eight urgent, twelve non-urgent and four unclear cases. They are grouped into only four situations; they are not 24 independent observations. All are training-ineligible and excluded from the 312 accepted training count. Exact message bodies do not match that training inventory, but this is not proof of unrelated semantic templates.

## Frozen pilot classifier results

Both arms used their existing 30-example training checkpoints, with seeds 42, 123 and 2026. No model was retrained, selected or repaired from these results.

| Check | General, seeds 42 / 123 / 2026 | Targeted, seeds 42 / 123 / 2026 |
|---|---|---|
| Correct 49h-to-48h label transition | 0/4, 0/4, 0/4 | 0/4, 0/4, 0/4 |
| All three boundary variants correct | 0/4, 0/4, 0/4 | 0/4, 0/4, 0/4 |
| Missing receipt correctly unclear | 0/4, 0/4, 0/4 | 0/4, 0/4, 0/4 |
| Optional urgency decoy correct | 3/4, 4/4, 3/4 | 4/4, 3/4, 3/4 |
| Completed action correct | 4/4, 4/4, 4/4 | 4/4, 4/4, 4/4 |
| All six variants correct | 0/4, 0/4, 0/4 | 0/4, 0/4, 0/4 |

Every checkpoint predicted urgent for all required-action variants, including the 49-hour and unknown-receipt cases. This supports a narrow conclusion: the pilot's development F1 improvement did not demonstrate successful application of the time rule on these cases. It does not establish that the model family cannot learn time reasoning.

## Unchanged extraction-plus-policy comparison

The existing Qwen3-4B extraction prompt, parser and deterministic policy were applied once to the same24 rows, with no retries or prompt changes. Results:23/24 correct, macro-F1 0.9659, no invalid outputs. All four boundary triplets, all four49h-to48h transitions and all four unknown-receipt cases were correct; three of four complete six-variant groups were correct. These are synthetic diagnostic scores, not real-world accuracy.

All16 required-action deadline timestamps matched the authored timestamps. Exact action-status agreement was19/24: three completed notices and one optional survey were assigned `none` rather than `resolved`/`optional` (all yield non-urgent), and one Hebrew optional survey was incorrectly assigned `required`. The literal evidence validator accepted that span because it appeared in the text, illustrating that literal evidence is not semantic correctness. That optionality error produced the only false urgent label.

The extraction system has explicit task-specific rules and a larger inference budget than GLiClass. This is a system comparison, not an isolated architecture effect. Mean recorded generation time was4.07 seconds per message on the local GPU; peak memory was not measured in this run. No significance claim is made from four situations.

All24 outputs completed and were saved. The initial reporting step failed because a shared metrics helper expected a memory field that this runner did not record. A corrected offline summarizer read the preserved outputs; no inference was repeated and no predictions were changed. Both the executed runner and current summarizer hashes are retained.

## Reproduction and provenance

`python src/evaluate_temporal_diagnostic.py --build-only` builds or verifies the frozen diagnostic. Without the flag, it evaluates all six local pilot checkpoints and refuses to overwrite an existing run. It needs those local checkpoints, the pinned environment and CUDA. Public dataset: `data/diagnostics/temporal_v1.jsonl`; aggregate results: `results/temporal_diagnostic_v1.json`; per-message predictions: `runs/diagnostics/temporal_v1/`.

The original executed runner is preserved as `runs/diagnostics/temporal_v1/runner.py`, with its hash verified against the result manifest. The current source also permits explicit invalid predictions in contrast scoring, so extraction failures can be counted without dropping rows. All scenario text and predictions in this directory are fictional and public; no private email text is included.

After the classifier result exists, `python src/evaluate_temporal_extraction.py` uses the same frozen diagnostic and cached pinned Qwen model. It refuses to overwrite its run directory. Results are in `results/temporal_extraction_v1.json`; original outputs, manifest and executed runner are in `runs/diagnostics/temporal_extraction_v1/`. The current summarizer can be invoked without a model by importing `summarize` from that module and passing the existing run directory as a `Path`.

Interpret these results separately from natural-real scores. Four situations are too few to claim general robustness, significance, or a language advantage. Future training may use the failure category, but must not use these diagnostic rows as independent final evidence afterward.
