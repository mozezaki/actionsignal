# ActionSignal: final completion checklist

Updated 1 January 2027. Finish by **9 January 2027, 18:00 Israel time**; working freeze 8 January. Presentation: 15 minutes. Owner: Daniel, with assistant implementation and review support.

Sources: [final-presentation guide](https://www.apartsin.com/teaching/guides/final-presentation.html) and [repository guide](https://www.apartsin.com/teaching/guides/github-submission.html), rechecked 1 January. Dates, sample targets and experimental choices below are our plan, not additional professor requirements. [Earlier checklist and progress history](history/ActionSignal_Final_Checklist_20270101_before_cleanup.md) are preserved; they do not override this checklist.

## Question and scope

**Do matched synthetic action/deadline contrasts improve notification urgency classification compared with equally sized ordinary synthetic training?** Test Hebrew and English messages about payments, appointments, services, administration, and personal/work tasks.

Input: subject, message and verified receipt time when available. Output: urgent, non_urgent, unclear. Required action within 48 hours, or explicitly immediately, is urgent. Optional, completed, or clearly later action is non-urgent. Missing action/timing context is unclear. Same-day cancellations without explicit required action remain a policy hold.

Example: a required form due 4 January at noon is non-urgent when received 1 January at noon, but urgent when received 3 January at noon. Optional registration remains non-urgent even when closing tonight. Preserve timezone evidence.

The contribution is the controlled bilingual comparison and explicit action/time evaluation, including negative findings. New models and repetitive generated volume are not themselves novelty. The professor has not reviewed this project; model-age and dataset-size feedback came from Daniel's separate package project.

## Requirement-to-evidence checklist

These entries summarize the guides. Completion requires evidence in the final package.

| Status | Requirement | Evidence / remaining work |
|---|---|---|
| Done | Clear task and scope | Definition above and README |
| Partial | Supported contributions | Data and trained models exist; final conclusions pending |
| Partial | Reproducible methods | Hashes, revisions and scripts exist; clean final run pending |
| Partial | Three models, fine-tuning, zero/few-shot | TF-IDF, GLiClass and Qwen on development; final comparison pending |
| Open | Comparable final evaluation | Lock labels, source groups, inputs and split |
| Partial | Results, variation and captions | Seed comparisons and ablations exist; refresh latest figures |
| Partial | Examples and error analysis | Timing diagnostic and errors exist; update current model cases |
| Open | Supported conclusions | Explain positive and negative evidence without causal overclaims |
| Done for development | Improvement cycles | Generator failures, pilot, expansion, fixed-update and policy experiments |
| Partial | Complete repository and slides | Public evidence exists; final artifacts and reproduction review pending |

## Current inventory

| Material | Count | Meaning |
|---|---:|---|
| New synthetic training inventory | 2,400 | 1,200/arm; 400/class, 600/language, 240/domain per arm |
| Separate synthetic extension candidates | 600 | 300/language, 200/class; 50 scenario families; not included in frozen scores |
| New real-source pool screened locally | 3,000 | 1,500 NUS SMS and 1,500 Enron emails; development-only AI annotations |
| Frozen filtered real representatives v1 | 2,565 | Historical snapshot; not additional messages |
| Current real inventory after follow-up 003 | 2,698 | 90 urgent / 1,563 non-urgent / 1,045 unclear; 706 full-text assistant labels and 1,992 model suggestions |
| Template-generated portion of frozen synthetic training | 2,088 | Rendering from 50 bilingual task definitions; substantial reuse; included in the 2,400 synthetic rows |
| Historical synthetic material | 210 | Separate from the controlled comparison |
| Reused real development set | 36 | 6 urgent, 19 non-urgent, 11 unclear; never an independent final test |
| Dot email candidates reviewed by assistant | 99 | 7 urgent, 43 non-urgent, 43 unclear, 6 policy holds; AI labels |
| Earlier human decisions | 38 | 5 potential links to seen material; 33 unflagged are not certified independent |
| Earlier public real provisional labels | 157 | AI annotations, development-exposed |
| Fresh public reserved candidates | 60 | 20 NUS, 40 Enron; unread semantically; not a final split |
| Earlier private reserved candidates | 9 | Not evaluated; labels/split need validation |
| SpamAssassin pilot | 30 reviewed | 6 service-notice cases: 3 non-urgent, 3 unclear; no urgent cases |
| Desktop Enron review | 266 fully read | 255 provisional AI labels: 6 urgent, 143 non-urgent, 106 unclear; 10 exclusions and one hold; four additional family-screen exclusions |

Counts are not additive: collections overlap and frozen copies are not new examples. The imported 10,800 NotifAI rows are synthetic source material, not accepted real notifications. Public-source timestamps are not automatically verified receipt times.

Daniel delegated semantic review to the assistant. Preserve AI attribution and unresolved holds. The 2,088 template instances received bank/rule review and exhaustive structural checks, not individual independent human review. See [generation/repetition audit](dataset_expansion_2400.md), [email review](../results/real_email_ai_review_20270101.json), and [public-source audit](real_dataset_shortlist_20270101.md).

NUS ID collisions were resolved by source ID plus body hash: no contributor overlap was found for the 20 reserved candidates. This does not certify semantic independence or a final test. Original reservations remain unchanged.

## Experiments

- [x] TF-IDF, full-weight GLiClass, Qwen zero/three-shot/extraction comparisons on the same 36 development messages.
- [x] Three GLiClass seeds for 30-per-arm and 156-per-arm comparisons; checkpoint reloads verified.
- [x] Fixed 30-update ablation, receipt masking, class errors and paired family bootstrap for historical comparisons.
- [x] Separate 24-row synthetic timing diagnostic across four families; no natural-message accuracy claim.
- [x] Freeze 1,200-per-arm development plan: five epochs, last checkpoint, seeds 42/123/2026 and input hashes.
- [x] Six TF-IDF fits on the 1,200-per-arm bundles.
- [x] All six 1,200-per-arm GLiClass runs completed; checkpoints and aggregate arithmetic validated. Mean macro-F1: 0.423 general / 0.411 targeted.
- [x] Unchanged timing diagnostic, class errors and paired family bootstrap completed for all six checkpoints.
- [x] Refresh and verify the English PPTX/PDF and Hebrew notes (16 main slides plus two optional appendices) using these results; saved as evidence drafts, not final submission.
- [x] Complete a separate 594-message AI-reference agreement comparison: twelve runs, all historical controls reproduced, every seed and 5,000-resample group-bootstrap intervals reported. GLiClass mean agreement macro-F1 0.345 general / 0.361 targeted; TF-IDF 0.226 / 0.199. This does not satisfy the independent human-gold evaluation gate. [Evidence](expanded_ai_agreement_results.md).
- [ ] Complete the prospective final comparison after a real-data lock. Final seeds are 13/42/73; never rename development runs as final.
- [x] Complete all four fixed Qwen variants on the same 594 AI references: zero-shot 0.521, three-shot 0.625, extraction/policy 0.602, Qwen3.5 zero-shot 0.627 macro-F1 agreement. Validate all class metrics, 126 extraction failures, three historical controls and nine paired comparisons. [Results](qwen_expanded_agreement_results.md). These do not close the independent evaluation gate.
- [x] Diagnose rejected evidence quotes and run a separately contracted post-hoc whitespace-parser replay: 126 to 40 invalid outputs, 0.602 to 0.671 macro-F1 agreement, all 468 formerly valid predictions unchanged. Preserve the original comparison and disclose adaptive method choice. [Audit and replay](qwen_whitespace_parser_ablation.md).

Historical GLiClass mean macro-F1: 0.496/0.535 at 30 rows per arm; 0.478/0.468 at 156 (general/targeted). The larger historical sample did not improve those means. Size, content and optimizer steps changed together; this is not a causal size-only learning curve. [Expanded comparison](matched156_model_comparison.md).

Qwen extraction-plus-policy achieved development macro-F1 0.642 versus 0.610 for three-shot; the paired uncertainty interval includes zero. [Extraction evidence](extraction_development_ablation.md). All scores remain limited by repeated reuse of 36 messages.

## Data and final-evaluation gates

- [x] Locate and audit all desktop downloads, duplicate archives and overlap with existing sources. [Report](downloaded_datasets_review_20270101.md).
- [ ] Complete download URL/release/license verification before redistribution; CSV attribution remains provisional. Primary distribution pages were rechecked on 1 January; [documented evidence and remaining gaps](source_distribution_check_20270101.md).
- [x] Read and sort the first 60 diverse Enron candidates; preserve AI-label provenance and exposure ledger.
- [x] Complete the 270-row Enron shortlist: 266 full-text reviews and four family-screen exclusions.
- [x] Exceed Daniel's 2,000-real-message volume target with 2,565 provisional representatives from a screened 3,000-row pool. This is our target, not an additional professor requirement.
- [x] Record 229 explicit assistant decisions within the new pool, including all retained urgent examples; keep the 120-case quality sample separate from targeted review. [Expansion evidence](real_scale_expansion_20270101.md).
- [ ] Improve the remaining model-only annotations. The 120-case audit showed 76.5% label agreement among jointly retained cases; the volume milestone does not establish benchmark quality.
- [x] Complete a separate 120-case follow-up review: 29 corrected retained labels and 12 new deferrals. Working inventory: 2,553 rows (43 urgent), with 321 assistant-reviewed labels and 2,232 model suggestions. Frozen exports and old scores remain unchanged. [Review evidence](../results/real_inventory_review_followup_001.json).
- [x] Scan unused sources for immediate-action candidates and review the first 60 of 193. Add 46 retained messages, including 16 urgent: working v2 has 2,599 rows and 59 urgent labels. [Evidence](../results/real_working_inventory_v2.json).
- [x] Review all remaining 133 immediate-action candidates: 104 retained, including 24 urgent. Working v3 now contains 2,703 rows, 83 urgent, 471 assistant-reviewed labels and 2,232 model suggestions. [Evidence](../results/real_working_inventory_v3.json).
- [ ] Repair eligible privacy exclusions before considering their inclusion. These source groups overlap development and cannot be called a group-independent test.
- [x] Review 21 targeted redaction repairs and recover 19 messages (3 urgent), while retaining one exclusion and one policy hold. Working v4 contains 2,722 messages, 86 urgent, 490 assistant-reviewed labels and 2,232 model suggestions. [Evidence](../results/real_working_inventory_v4.json).
- [x] Refresh private offline review page and CSV to working v4, preserving compatible prior browser decisions without treating AI labels as human reviews.
- [x] Complete a second 120-case follow-up review: 24 corrected retained labels, 10 exclusions and three policy holds. Current inventory: 2,709 messages, including 88 urgent; 597 assistant-reviewed and 2,112 model-suggested labels. [Evidence](../results/real_inventory_review_followup_002.json).
- [x] Complete a third 120-case follow-up review: 20 corrected retained labels, nine exclusions and two holds. Latest inventory: 2,698 messages, including 90 urgent; 706 assistant-reviewed and 1,992 model-suggested labels. Retain 267 inherited conservative groups and all 14 overlap-held development rows. The frozen 594-reference experiment is unchanged. [Review](../results/real_inventory_review_followup_003.json), [group inheritance](../results/real_inherited_groups_followup003.json).
- [x] Document [simulated receipt context](simulated_receipt_context_protocol.md) separately from original real timestamps and genuine real-data counts. No simulated dates or new training results claimed.
- [ ] Review relevant candidates, redact identifiers, deduplicate and preserve source/template/contributor groups. Avoid Indian content as requested.
- [ ] Prioritize genuine required-action urgent cases and Hebrew coverage. Aim for 50 validation and 100 test examples, with 25/class in test if feasible; never force labels or conceal enriched sampling.
- [ ] Resolve the six cancellation-policy holds before label freeze; document changes and affected historical results.
- [ ] Finish privacy, receipt, exposure and family audits. Real/held-out text must never become generation input. Translations are derivatives, not new native Hebrew messages.
- [x] Audit the current source/family graph: 268 conservative groups; urgent cases span 55 groups. Record one possible reserved-candidate overlap and propagate a hold across 14 linked development rows. Reserved text remains semantically unread; 59 unflagged public candidates are not automatically approved. [Audit](real_split_group_audit_20270101.md).
- [ ] Seek independent second review where feasible. Otherwise disclose single/AI annotation; never claim inter-human agreement or independent human gold.
- [x] Prepare a private label-blind page for the 59 unflagged public reserved candidates, excluding the one overlap-held source group. Preserve all original reservations and the nine private candidates. Add an importer that retains overlap holds for older exports. No human labels or final-test approvals have been added. [Review steps](reserved_review_next_step.md).
- [ ] Lock labels, group assignments, hashes, model revisions, prompts, hyperparameters and selection rules before scoring.
- [x] Implement a final-lock preflight that rejects missing approvals, AI labels, simulated context, unsupported receipt claims and group overlap. The pending marker correctly returns blocked without model execution. Add the Qwen3.5 and whitespace-parser conditions prospectively and declare the small-data fallback before new held-out scoring. This prepares the gate; it does not pass it. [Contract](final_lock_contract.md).
- [ ] Execute the [final evaluation protocol](final_evaluation_protocol.md), report all declared systems/seeds, invalid outputs, class support, latency and memory. Do not tune on the test and call the rerun independent.

The real-evaluation gap and annotation quality take priority over further synthetic volume. The newer synthetic inventory now totals 3,000, including the separate 600-row extension. No paid cloud services without a budget. The presentation refresh separates the 594 AI-reference comparison from the historical 36-message controls. Final split decisions and final results remain pending.

**Exposure audit update:** an automated comparison of the 38 human decisions against 142 already exposed representations flags five potential family links (4 non-urgent, 1 unclear). The 33 unflagged rows include only one urgent and no unclear messages; they are not cleared as independent test data. Labels remain unchanged. See [the updated readiness assessment](real_evaluation_readiness_update_20270101.md).

## Submission and rehearsal

- [ ] Align README, results, figures, slides and Hebrew notes to validated evidence.
- [x] Refresh the evidence draft with 2,709 real messages, 597 full-text assistant labels, 2,112 model suggestions, and the separate synthetic extension. Keep 16 main slides / 900 seconds plus two appendices; final evaluation remains open.
- [x] Refresh again after follow-up 003 and the completed Qwen comparison: 2,698 real messages, 706 assistant labels, 1,992 model suggestions, and all sixteen model conditions on 594 AI references. Verify the 18-slide bundle, Hebrew notes, 900-second plan and source hashes. Preserve the preceding manifest.
- [ ] Show generation steps, model inputs/outputs and success/failure cases. Mark illustrative examples separately from measured predictions.
- [x] Publish a pipeline figure and all 24 recorded synthetic diagnostic cases, including six GLiClass checkpoints and Qwen extraction outputs. Keep their synthetic, post-development provenance explicit; integrate selected examples into the final talk.
- [x] Verify public setup, synthetic preparation, tests, aggregate checks, CPU inference and presentation generation in a clean checkout. [Successful workflow for the follow-up 003 snapshot](https://github.com/mozezaki/actionsignal/actions/runs/53159989036). Private message scores still require authorized local data and pinned model/checkpoint access; public CI verifies execution and arithmetic, not independent annotation correctness.
- [ ] Check licenses, dependencies, model revisions, sample/access instructions, visual abstract, pipeline and contributions.
- [ ] Keep private bodies, per-message predictions, secrets and unnecessary checkpoints off GitHub; publish an explicit reviewed file list.
- [ ] Retain proposal/midterm artifacts; publish final English PPTX/PDF and Hebrew notes; verify links and readability.
- [ ] Locate the original proposal artifact. The current repository tree contains the midterm PDF/PPTX but no identifiable proposal file; do not reconstruct a document and present it as the original submission.
- [ ] Rehearse the complete 15-minute talk and explain provenance, novelty, negative results and leakage controls without reading slides.

## Schedule

| Date | Exit condition |
|---|---|
| Jan 1-2 | Expanded development comparison and new real-source intake |
| Jan 3 | Resolve policy and freeze feasible evaluation data, or document exact shortfall |
| Jan 4-5 | Model selection and reproducible final configurations |
| Jan 6 | Locked evaluation and uncertainty analysis |
| Jan 7 | Final figures, errors, conclusions and demo |
| Jan 8 | Freeze slides/repository; full timed rehearsal |
| Jan 9 | Repair presentation/reproduction issues, verify deliverables, submit by 18:00 |

If the real-evaluation gate is unmet, present development evidence and the limitation explicitly. Never fabricate completion to match the date.
