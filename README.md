# ActionSignal — Notification Urgency Classification

Can matched synthetic action/deadline contrasts improve urgency classification on real Hebrew and English notifications?

**Deadline: 9 January 2027. Current phase: development experiments and data expansion. No independent final-test result exists.**

Input: subject, message and a genuine receipt timestamp where available. Output: **urgent / non_urgent / unclear**. Required action within 48 hours or explicitly now/ASAP is urgent. Optional, completed or clearly later action is non-urgent. Insufficient action/timing context is unclear. Same-day cancellations without explicit action remain a pending policy decision.

## Start here

![ActionSignal input, model alternatives and urgency output](visuals/pipeline.svg)

The branches are separate experimental systems, not an ensemble. TF-IDF and GLiClass use the matched synthetic arms; Qwen uses fixed prompts. Its extraction-plus-policy variant is not a fourth model family. The figure separates current development evidence from pending independent evaluation.

- [Working final checklist](docs/ActionSignal_Final_Checklist.md)
- [Real-data expansion and follow-up review: 2,698 working real examples and 600 additional synthetic candidates](docs/real_scale_expansion_20270101.md)
- [Frozen synthetic experimental inventory](results/new_synthetic_inventory.json) and [separate 600-message extension](results/synthetic_extension_600.json)
- [Latest 1,200-per-arm comparison](docs/matched1200_model_comparison.md), [156-per-arm comparison](docs/matched156_model_comparison.md), and [earlier pilot](docs/reviewed_pilot_model_comparison.md)
- [Fixed-update ablation](docs/fixed_update_ablation.md) and [class error analysis](docs/expansion_error_analysis.md)
- [Extraction + policy comparison](docs/extraction_development_ablation.md)
- [Receipt-time ablation](docs/receipt_masking_development_ablation.md)
- [Real-source audit](docs/real_dataset_search.md) and [human-review preparation](docs/fresh_public_human_review.md)
- [Next human-review step: 59 reserved candidates](docs/reserved_review_next_step.md), excluding the overlap-held candidate and preserving label blindness
- [Final-evaluation lock contract](docs/final_lock_contract.md): required human/audit evidence; the current lock remains pending
- [Final-presentation evidence draft](docs/final_evidence_draft.md)
- [45-minute rehearsal plan and Hebrew practice answers](docs/presentation_rehearsal.md)
- [Recorded synthetic input/output and failure cases](docs/recorded_prediction_examples.md): all 24 cases and seven system/checkpoint outputs, with no private messages
- [Updated real-evaluation readiness](docs/real_evaluation_readiness_update_20270101.md): potential exposure links and remaining class-coverage gaps
- [Split-group audit](docs/real_split_group_audit_20270101.md): 267 inherited groups after the latest review; one possible reserved overlap remains held
- [New 594-message AI-reference comparison](docs/expanded_ai_agreement_results.md): all twelve runs complete; exploratory agreement, not independent human-gold accuracy
- [Four Qwen variants on the same 594 references](docs/qwen_expanded_agreement_results.md): fixed prompts, class metrics, invalid outputs and paired intervals
- [Post-hoc whitespace-parser ablation](docs/qwen_whitespace_parser_ablation.md): diagnose and replay formatting failures; the original fixed scores remain unchanged
- [Evaluation evidence map](docs/evaluation_evidence_map.md): what each reference set and diagnostic can establish
- [Source distribution check](docs/source_distribution_check_20270101.md): primary-source terms and unresolved CSV release attribution

## Current evidence - 1 January 2027

| Material | Count | Status |
|---|---:|---|
| New synthetic training messages | 2,400 | 1,200/arm; includes2,088 controlled template instantiations; bank/rule review and automated QA |
| Separate synthetic extension | 600 | 300 Hebrew / 300 English; 50 authored scenario families; outside frozen experiments |
| New real-source pool screened locally | 3,000 | 1,500 NUS SMS / 1,500 Enron emails; AI suggestions, private development data |
| Frozen provisional real export v1 | 2,565 | 42 urgent, 1,502 non-urgent, 1,021 unclear; preserved for provenance |
| Working real inventory after follow-up 003 | 2,698 | 90 urgent, 1,563 non-urgent, 1,045 unclear; 706 assistant-reviewed labels and 1,992 model suggestions; earlier snapshots preserved |
| Separate completed Enron shortlist | 266 fully read | 255 provisional labels, 10 exclusions, one hold; four additional candidates excluded by family screening |
| Supplied real email candidates reviewed by assistant | 99 | 7urgent,43non-urgent,43unclear,6policy holds; not human gold or an independent test |
| Seen real development messages | 36 | 6 urgent, 19 non-urgent, 11 unclear; reused development data |
| Additional human decisions | 38 | 36 non-urgent, 1 urgent, 1 unclear; pending group audit |
| Public real provisional AI labels | 157 | Development only; no human gold claim |
| Fresh real candidates | 60 | Awaiting human decisions; reserved from further development review |
| Earlier private reserved candidates | 9 | Not evaluated; labels/split still to validate |

The historical 210 synthetic rows are separate. The 10,800 imported NotifAI rows are synthetic source material, not real data or approved urgency labels. All2,400 specifications are now filled; frozen copies are not counted twice. See [generation method and repetition audit](docs/dataset_expansion_2400.md). Public-source dates are not silently treated as receipt times.

**The real-data volume target is met, but label quality and urgent coverage remain open.** On the original 120-case assistant audit, local-model labels agreed on 88/115 jointly retained cases (76.5%). This is two-AI annotation agreement, not classifier accuracy. Three separate 120-case follow-ups corrected 29, 24 and 20 retained labels and deferred 12, 13 and 11 messages respectively. All 193 subsequent immediate-action candidates are reviewed; 150 were retained initially and targeted redaction recovered 19 more. All 90 current urgent labels have explicit full-text assistant review. The remaining 1,992 model-only labels are provisional; no newly collected row is a final-test example. Frozen inventories and earlier export snapshots remain preserved. The 600-message synthetic extension brings the newer synthetic inventory to 3,000 without changing the frozen training arms or their reported scores. [Counts, methods and limitations](docs/real_scale_expansion_20270101.md).

[Simulated receipt-context protocol](docs/simulated_receipt_context_protocol.md): hypothetical timing must be stored separately and disclosed as augmentation, never as verified real metadata. No simulated dates have been added to the real inventory.

## Latest matched development comparison

A separate larger **AI-reference agreement** analysis now uses 594 fully assistant-labeled development messages in 135 groups (87 urgent / 280 non-urgent / 227 unclear). It excludes the three reviewed members of the group linked to a reserved candidate. All twelve systems reproduced their old control predictions. Mean macro-F1 agreement is **0.226 / 0.199 for TF-IDF** and **0.345 / 0.361 for GLiClass** (general / targeted). GLiClass's targeted effect varies by seed; its 384-token input limit truncates 122 messages. These are historical English, enriched, AI-labeled references; no independent human-gold performance or overall reliable gain is established. [Protocol, every seed and paired intervals](docs/expanded_ai_agreement_results.md).

The four fixed Qwen variants also completed on these same 594 references:

| Condition | Macro-F1 agreement | Urgent recall | Invalid outputs |
|---|---:|---:|---:|
| Qwen3 zero-shot | 0.521 | 0.828 | 0 |
| Qwen3 three-shot | 0.625 | 0.667 | 0 |
| Qwen3 extraction + policy | 0.602 | 0.540 | 126 |
| Qwen3.5 zero-shot | 0.627 | 0.644 | 0 |

Three-shot improves macro-F1 agreement over Qwen3 zero-shot but lowers urgent recall. Extraction has 122 nonliteral-evidence failures, two deadline-evidence mismatches and two invalid deadlines; all remain errors. Its difference from three-shot is -0.023, with a paired 95% group-bootstrap interval [-0.077, +0.034]. Qwen3.5 also screened the source pool, creating possible annotation-family bias; the tiny observed difference from three-shot does not establish superiority. [All runs, nine paired comparisons and local latency limitations](docs/qwen_expanded_agreement_results.md).

The historical comparison below remains unchanged and uses a different reference set:

All six full-weight GLiClass runs and six TF-IDF fits completed on 1,200 training rows per arm, evaluated on the same 36 development messages.

| Model | General macro-F1 | Targeted macro-F1 |
|---|---:|---:|
| TF-IDF + logistic regression | 0.391 | 0.411 |
| Fine-tuned GLiClass | 0.423 | 0.411 |

GLiClass sample seed SD is 0.064 / 0.008. Every checkpoint reloaded successfully. GLiClass means declined from the 156-per-arm comparison; TF-IDF means increased. Targeted training did not establish an overall advantage. The temporal diagnostic still found zero correct missing-receipt cases in all six runs; only two general-arm runs handled one of four deadline transitions. These are development findings, not final-test scores. [Full comparison and reproduction](docs/matched1200_model_comparison.md).

## Historical matched training pilot

**Earlier expanded experiment:** the312-row bundle was used in matched156-per-arm runs. The new2,400-row bundle has now also completed its development comparison (below). Three-seed GLiClass mean macro-F1 was **0.478 general / 0.468 targeted**; TF-IDF was **0.333 / 0.310**. Both models' means declined relative to the earlier pilot below. All six GLiClass checkpoints reloaded successfully, but all missed the expected 49-to-48-hour transition in the separate synthetic diagnostic. These are negative development findings, not final-test results. See [settings, limitations and reproduction](docs/matched156_model_comparison.md).

The earlier runs below used **only the first 60 new synthetic messages: 30 per arm**, evaluated on the same 36 previously seen real messages. Their results are preserved separately from the expanded experiment.

| Model | General macro-F1 | Targeted macro-F1 |
|---|---:|---:|
| Character TF-IDF + logistic regression | 0.433 | 0.368 |
| Full-weight fine-tuned GLiClass | 0.496 | 0.535 |

GLiClass reports means across seeds 42/123/2026 (sample SD 0.044/0.046). All six checkpoints reloaded successfully. The TF-IDF solver produced identical scores across seeds. **Targeted training helped GLiClass but hurt TF-IDF in this small pilot; no universal benefit is claimed.**

Separate Qwen3-4B experiments on the same development rows: zero-shot macro-F1 0.330, three-shot 0.610, extraction-plus-policy 0.642. The extraction-versus-three-shot bootstrap interval includes zero; extraction also produced three invalid outputs. These prompt experiments do not use the same training procedure as the matched arms.

Hiding receipt time in the three targeted GLiClass checkpoints reduced mean macro-F1 from 0.535 to 0.507. This is input sensitivity, not proof of correct date arithmetic. All results remain exploratory development evidence.

## Data quality and reproducibility

For a runnable CPU example without private data or a model download, follow the [public inference demo](docs/public_inference_demo.md). It regenerates the frozen synthetic bundles and runs both TF-IDF baselines on an authored notification. This is an execution example, not a new evaluation result.

Each accepted new row records its source method, review decision, literal evidence and AI attribution. Authoring and review are not independent. The new batches have matched class/language/domain counts between arms; the full 2,400-row inventory now has equal domain counts. The local-generation trial and its repairs are preserved separately from assistant-authored batches.

```bash
python -m unittest discover -s tests -v
python src/audit_new_synthetic_inventory.py
python src/check_final_evidence.py
```

Model configuration and pinned revisions: [config/final_models.json](config/final_models.json). See the linked experiment documents for commands and hashes. The public checks verify aggregate arithmetic without private data or model downloads. Fixture-based review-page JavaScript checks are documented separately. Private source text, per-message predictions and checkpoint files are not distributed; external reproduction of private scores is therefore limited.

## Deadline diagnostic

A separate24-row synthetic diagnostic exposes a pilot failure: all six GLiClass checkpoints miss the49h-to48h transition and unknown-receipt cases in all four situations. The unchanged extraction-plus-policy system gets23/24 correct, with one optionality error. This is development evidence, not real-test accuracy. See [the diagnostic and limitations](docs/temporal_diagnostic_v1.md).

## Before final submission

Audit the expanded training data, obtain more independently reviewed urgent/unclear real examples, resolve the policy edge case, audit source/template groups, freeze a final test and run the predeclared comparisons. The current 16-slide main talk with two optional appendices and Hebrew notes explicitly show these gaps; they are not the final submission package.

## Historical midterm

Earlier results and files are retained, not replaced by newer scores: [public PDF](presentation/Public_Midterm.pdf), [PPTX](presentation/Public_Midterm.pptx), [historical results](results/README.md), [original reproduction guide](docs/reproduction.md), [related work](docs/related_work.md), and [changelog](CHANGELOG.md). Historical experiment freezes do not apply to the active final phase.

Real-message bodies stay private. Only explicitly reviewed synthetic material, public-source annotation metadata and aggregate evidence are published. Do not upload the entire local research workspace.

## Project ownership and assistance

Daniel is the sole student project owner: task and scope decisions, supplied data sources and local computing environment, review decisions where explicitly recorded, and responsibility for the presentation and submission. AI assistance was used for code and synthetic-data authoring, provisional message annotation, experiment orchestration, analysis and documentation. AI review is not a second human annotator; every dataset report keeps those origins separate.

The local workflows require no API keys or environment variables; [.env.example](.env.example) records that setup. Dataset distribution terms and unresolved release attribution are documented in the [source check](docs/source_distribution_check_20270101.md). A repository-wide code license has not yet been selected; source and model licenses do not automatically license all repository contents.
