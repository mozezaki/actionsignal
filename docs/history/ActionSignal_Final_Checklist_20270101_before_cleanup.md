> Historical snapshot. The active checklist is [here](../ActionSignal_Final_Checklist.md). Relative links were relocated for this archive folder.

# ActionSignal — final completion checklist

**Finish by: 9 January 2027, 18:00 Israel time.** Working freeze: 8 January. Owner: Daniel, with assistant implementation/research support. Updated30 December2026. The professor has not reviewed this notification project; feedback about old models and small data came from the separate package project.

Sources: [final presentation guide](https://www.apartsin.com/teaching/guides/final-presentation.html), [repository submission guide](https://www.apartsin.com/teaching/guides/github-submission.html). This is a working plan, not a claim that the final is complete.

## Recommended final scope

**Current review policy,30December2026:** Daniel delegated the two pending reviews to the assistant. The synthetic60 are now AI-reviewed (58 unchanged,2 revised) and eligible for training; the additional7 real labels are provisional AI annotations. No need to wait for those CSVs. Human approvals are not fabricated. See docs/assistant_review_round1.md; this update supersedes earlier instructions below to wait for Daniel's pilot review.

**Question:** Do matched synthetic action/deadline contrasts improve Hebrew/English notification urgency classification on new real messages, compared with equally sized ordinary synthetic training?

Input: subject, notification text, receipt timestamp where genuinely available. Output: urgent / non_urgent / unclear. Target users: people triaging incoming service and administrative notices. Keep payments, appointments, deliveries/services, administration and personal/work notices. Exclude known scams, verification codes and clinical interpretation.

Proposed contribution: a bilingual contrastive dataset and evaluation protocol that separates action requirement, time remaining and missing context. Add an interpretable extraction-plus-policy variant to test whether explicit time arithmetic helps. This applies established counterfactual methods; neither using a recent model nor producing thousands of messages is itself novelty. Do not claim a first-of-its-kind method without evidence.

Concrete example: “Submit the form by4January12:00.” Received1January12:00 means72h remaining; received3January12:00 means24h. Under our policy, the required-action label changes. “Optional registration closes tonight” remains non-urgent. Compare these cases without letting template siblings cross partitions.

## Requirement-to-evidence checklist

The requirement column condenses the professor's guides. Evidence and targets are our implementation choices.

| Done | Requirement | ActionSignal acceptance evidence | Due |
|---|---|---|---|
| [x] | Clear final task | Scope/question above; confirm policy before new labels | Dec30 |
| [ ] | Evidence-backed contributions | Separate completed dataset/model/protocol/results from proposals | Jan8 |
| [ ] | Reproducible methodology | Source revisions, hashes, prompts, review audit, splits, configurations | Jan3 |
| [ ] | Three models; trained/fine-tuned model; zero/few-shot variants | TF-IDF, fine-tuned GLiClass, Qwen zero/few-shot; actual checkpoints and outputs | Jan5 |
| [ ] | Comparable evaluation conditions | Identical locked rows, fields, labels and metric implementation | Jan6 |
| [ ] | Baselines, alternatives and relevant ablations | Equal-size general/targeted; direct/extracted policy; timing ablation | Jan6 |
| [ ] | Variation, readable charts and captions | Three training seeds; per-class counts; paired family bootstrap | Jan7 |
| [ ] | Interpretation and representative errors | Deadline arithmetic, optionality, missing context, language slices | Jan7 |
| [ ] | Data, generation and model examples | Actual approved examples; successful and failed predictions | Jan7 |
| [ ] | Supported conclusions and specific future work | Report negative results; no significance claims without evidence | Jan8 |
| [ ] | Multiple improvement cycles | Retain midterm evidence, pilot QA, corrected process and final comparison | Jan7 |
| [ ] | Complete repository and reproducibility | Clean environment run, commands, sample data, checkpoints, visual abstract, licenses | Jan8 |
| [ ] | Standalone final presentation | Final PPTX/PDF, Hebrew script; earlier slides retained; rehearsal | Jan9 |

## Current inventory — do not confuse counts

**1 January 2027 update (supersedes older progress notes below):** the controlled synthetic inventory is now 2,400 unique exact-text rows, 1,200 per arm. The additional 2,088 rows use 50 bilingual task definitions and substantial template reuse; they are not 2,088 independent scenarios or individually human-reviewed messages. All 99 Dot email candidates have received assistant review: 7 urgent, 43 non-urgent, 43 unclear, and 6 unresolved policy holds. These remain AI annotations, with no promotion to human gold or an independent test set. Six TF-IDF fits on the 1,200-per-arm bundles are complete; the six GLiClass development runs are in progress. The older 312-row results below remain historical evidence.

The SpamAssassin service-notice pilot reviewed 30 emails and found only 6 relevant cases (3 non-urgent, 3 unclear). No urgent cases or final-test rows were added. See [source audit](../real_dataset_shortlist_20270101.md). Daniel is downloading three additional datasets; their identities and locations have not yet been supplied.

- **Fixed-update ablation complete:** six expanded-pool GLiClass runs capped at30 updates achieved mean macro-F1 0.456 general / 0.402 targeted. All checkpoints reloaded and actual exposure counts were verified. The cap did not recover pilot performance; see [fixed-update evidence](../fixed_update_ablation.md). This is development evidence, not completion of final evaluation.
- **312 accepted new synthetic rows, 156/arm:** all now used in six GLiClass fine-tunes and six TF-IDF fits. Expanded mean development macro-F1: GLiClass0.478/0.468 and TF-IDF0.333/0.310 (general/targeted), lower than the earlier30/arm pilot. All six neural checkpoints failed the expected49-to-48-hour transition on the synthetic diagnostic. See [expanded comparison](../matched156_model_comparison.md). Final real evaluation remains pending; do not mark its gates complete.
- **210 historical synthetic messages:**180 AI-reviewed training examples plus30 reviewed/adjudicated pilot examples. Preserve prior experiments separately.
- **36 seen real development messages:**6urgent,19non-urgent,11unclear. These are not independent test data.
- **9 reserved real candidates:**still need human labels and split checks. No model evaluation on them during this work.
- **10,800 newly downloaded public synthetic rows:**NotifAI source snapshot. English-script filter and exact deduplication yielded8,450 candidates, **zero accepted urgency labels**. Source claims16,000; actual pinned file has10,800.
- **40 recent emails retrieved;38 reviewed:**two from20December omitted conservatively. Imported36 non-urgent,1 urgent and1 unclear human decisions. All38 remain unassigned pending privacy/scope/family audit; they are not a locked test set.
- **2,400 generation specifications now filled:**1,200 rows per arm, matched across class/language/domain. Template reuse and review coverage are disclosed; independent evaluation remains pending.

## Data target and quality gates

1. **Core goal:2,400 accepted newly generated training messages**,1,200 general and1,200 targeted. Each arm:400/class,600Hebrew+600English,240/domain. General examples are independent; targeted examples form coherent contrasts. Match generator/version, format, length distribution, domain, language and class counts. Keep the old210 separate from this controlled comparison.
2. **Public source pool:**screen NotifAI in stages. Start with300 stratified candidates, reannotate under our policy, preserve source provenance. Use any accepted common-source subset identically in both arms; it must not create an unequal-data advantage. Report with/without this shared subset as a secondary comparison only if time allows.
3. **Real target:150 newly accepted messages**, not150 retrieved emails. Aim for50 validation and100 locked test, with at least25/class in the test if collection allows; never force labels. If rare classes are oversampled, call this a class-balanced diagnostic test and report the sampling procedure. Also retain a small unfiltered chronological sample to describe natural prevalence if feasible.
4. The38-message page is intake only. Decide splits by source/provider/template family before model development uses new labels. Test messages, paraphrases and translations must never become training prompts or few-shot examples. The9 reserved candidates can join only after duplicate/family checks.
5. **Generation pilot:**60 messages,30/arm, both languages and all five domains. Review all60 for naturalness, semantic label correctness, optionality, times and duplicates. Require at least90% first-pass semantic acceptance and no unresolved systematic error before scale-up. This90% is an operational QA gate, not a statistical guarantee.
6. **Large batches:**automated checks on every row; human audit at least10% stratified by arm/language/class/domain, plus every flagged row. Record sample denominators and first-pass decisions. Unsampled rows remain machine-screened; never describe all2,400 as human-approved. If systematic errors appear, quarantine and fix the entire affected stratum.
7. Get an independent second annotator for a feasible subset (target30real+60synthetic), before discussion. Report agreement and disagreements separately from adjudication. If unavailable, disclose single-annotator evaluation; do not present AI-human agreement as inter-human reliability.
8. **Stretch:4,800 accepted training messages** only if the core data and all model pilots are working by3January. Extra volume is optional; the clean real test and completed experiments take priority. Track scenarios/families as well as row counts.

## Model plan — three actual model families/baselines

| Model | Role | Training / comparison | Why |
|---|---|---|---|
| Character TF-IDF + logistic regression | Cheap reference | Train both equal-size arms, three seeds | Shows whether expensive models add value; keep despite its age |
| knowledgator/gliclass-multilang-mini | Main modern classifier | Fine-tune model weights on both arms; zero-shot reference | ~288M multilingual model; model card explicitly includes Hebrew; practical16GB-GPU starting point |
| Qwen/Qwen3-4B-Instruct-2507 | Instruction-model comparator | Fixed zero-shot and fixed few-shot prompts; optional QLoRA after core runs | Modern4B non-thinking checkpoint; manageable candidate for local inference |

Qwen extraction-plus-policy is an ablation of the Qwen system, not a fourth independent model. Two prompts for one checkpoint do not replace the three-model requirement. Use canonical model IDs plus immutable downloaded revisions, exact versions and actual measured hardware memory. GPU observed: RTX5070Ti,16GB. Fitting a training job still requires a smoke test.

Fallback by2January: if GLiClass training integration fails, fine-tune a Qwen3 small checkpoint with LoRA and keep GLiClass zero-shot as the third distinct model. If quantization/Windows dependencies block LoRA, use a verified small multilingual encoder fine-tuning path. Record the change; do not quietly substitute an old baseline and call it new. No paid cloud run without a chosen budget.

## Experiments and evaluation lock

The [prospective final evaluation protocol](../final_evaluation_protocol.md) makes the procedure below concrete. It is written after development results, before final evaluation; no test lock is complete. Final training seeds remain13/42/73. Completed development runs used42/123/2026 and must not be relabeled as final experiments.

- E1:TF-IDF and fine-tuned GLiClass, general1,200 vs targeted1,200, same validation/test, seeds13/42/73. Use validation macro-F1 for selection. Balance class/language/domain and match compute/search budgets.
- E2:Qwen zero-shot vs fixed few-shot (examples only from training/development). Freeze prompts before test. Invalid outputs count as failures and are reported; do not silently drop them.
- E3:Qwen direct classification vs extracted required-action/deadline facts plus deterministic policy. Record extraction errors separately from policy/arithmetic errors. A correct rule engine is not proof of a correct classifier.
- E4:targeted-trained model with/without receipt-time input on diagnostic cases whose label depends on that input. Report it as an ablation, with gold labels unchanged and its purpose explicit.
- E5:optional500/1,000/1,200 per-arm learning curve only after core comparisons; use nested group-safe subsets. Avoid turning the final test into repeated tuning feedback.
- Metrics:macro-F1 primary; per-class precision/recall/F1 and counts, confusion matrix, urgent false-negative and false-positive counts, Hebrew/English and domain slices, batch1 latency and peak memory. Runtime context must accompany cost/latency claims.
- Diagnostic contrast benchmark:separate previously unused scenario families; measure fraction of groups with every variant correct, expected label-change accuracy, and robustness to urgency-word decoys. Keep natural-real and synthetic-diagnostic scores separate.
- Uncertainty:report mean/spread across training seeds; paired bootstrap over independent source/template families on the locked test where sample size allows. Distinguish this from seed variability. Small class counts remain a limitation.
- Lock chosen configurations, model revisions, prompts and test manifest before the final test run. A single scheduled evaluation batch may score all preregistered systems/seeds. No fixing prompts from test errors and calling the rerun independent.

## Working schedule

| Date | Assistant work | Daniel's task | Exit condition |
|---|---|---|---|
| Dec30 | Requirements mapping, source audit/intake, specifications, policy prototype, review page | Review first38 emails; provide exclusions/corrections | Written scope and actionable intake |
| Dec31 | Generator60-row pilot; more real-message retrieval; review tooling | Review pilot and next real batch | Generation errors understood; policy clarified |
| Jan1 | Group/dedup audit; manifests; dependency/model smoke tests | Finish first100 real reviews; second reviewer if available | Group-safe candidate splits and usable model setup |
| Jan2 | Scale batches; audit failures; baseline runs | Review flagged rows and missing real classes |2,400 accepted target or documented shortfall; fine-tuning runs |
| Jan3 | Complete training corpus, source ledger and EDA | Finalize real labels and unresolved cases | Freeze data and test split; stretch decision |
| Jan4–5 | Three-model experiments; equal-size comparison; dev-only refinements | Check examples and explain method | Chosen systems/configs and saved checkpoints |
| Jan6 | Locked final evaluation, timing/memory, uncertainty | Review failure categories after scoring | Final raw results; no test-driven retuning |
| Jan7 | Figures, error analysis, conclusions, inference demo | Practice explaining results | Evidence complete |
| Jan8 | Final English slides, Hebrew notes, clean-run reproduction, GitHub audit | Full timed rehearsal | Submission candidate frozen |
| Jan9 | Fix presentation/reproduction issues only; verify links/files | Final rehearsal and submit by18:00 | Complete deliverables; backups available |

## Package-project lessons applied

- Select contemporary models for a reason; retain a simple baseline for comparison.
- Pilot generation before a large run. Thousands of repetitive or mislabeled samples are not progress.
- Make the original contribution testable: matched contrasts and time/context sensitivity, not “we usedAI.”
- Train/fine-tune actual model parameters, show the checkpoint and measured results.
- Show both failures and successes; no cherry-picked examples or invented improvement.
- Reproduce the final pipeline in a clean environment. Freeze experiments early enough to explain them.

## Progress completed today

- [x] Read both official guides and current version4 midterm report.
- [x] Verified repository is now [mozezaki/actionsignal](https://github.com/mozezaki/actionsignal).
- [x] Downloaded and hashed NotifAI snapshot; imported candidates without automatic label mapping.
- [x] Searched recent mail and built private38-message review page; returned labels subsequently imported.
- [x] Created balanced2,400-row generation specification (zero messages generated by this step).
- [x] Implemented experimental action/time policy and eight boundary tests; four intake/planning tests passed.
- [x] Implemented source-checked private CSV review import; six new tests pass, all38 local tests pass. GitHub CI passed commit551675f. The returned38-row real CSV has now passed source/ID/receipt validation; see results/real_review_round1_summary.json.
- [x] Isolated environment installed and locked. GLiClass GPU optimizer smoke passed: six authored fixtures, one update, finite gradients,101 small parameter tensors changed,11.77s and2.88GB peak allocated memory. See results/gliclass_smoke.json. This is engineering verification, not a research experiment.
- [x] Local generation works through Transformers without Ollama. Qwen3-4B quality screening failed; English trial saved18 proposed drafts before a structural failure. Zero new accepted training rows. See results/generation_pilot_quality.json.
- [x] Qwen3.5-4B local inference works, but the native Hebrew generator trial also failed format/language screening.
- [x] Created a separate60-row interactive assistant-authored pilot:30 messages/arm,30 Hebrew and30 English,10 proposed labels/class/arm. All remain unapproved. Fixed-wording review page prepared.
- [x] Assistant reviewed all60 pilot rows under Daniel's delegated authorization:58 unchanged,2 revisions. The resulting60 are AI-reviewed training data, not human-approved. Preserve exact artifacts and disclose self-review and interactive-generation limitations.
- [x] GLiClass snapshot downloaded and actual optimizer smoke test passed in the isolated environment.
- [x] Qwen3-4B and Qwen3.5-4B downloaded and local generation executed; this does not establish classifier accuracy.
- [ ] Full training on approved final data and final locked zero/few-shot comparisons remain pending; historical development comparisons are recorded below.
- [ ] Freeze policy including expired/contradictory deadline edge cases after review. Existing labels/results remain unchanged.

Next action:review and audit the expanded REAL message pool, as Daniel requested. New synthetic accepted inventory is312, with further scale-up paused for real review and diagnosis. The99 Dot email candidates have a private review page and validated importer;15 family links were retained by AI review, including9 to historical development. None of the99 is human-approved yet. The38 earlier human real decisions remain pending split audit (36 non-urgent,1 urgent,1 unclear);7 additional AI labels are provisional. Real urgent coverage remains inadequate for strong claims. The public message pool has488 NUS SMS and500 Enron emails;3,655 intent sentences are separate. Full Enron transfer was blocked;290,455,552 cached bytes were screened explicitly as an incomplete prefix, yielding500 candidates from89 mailboxes. No complete-download claim is made.


### Latest continuation update,30Dec2026

- [x] Ollama is now reachable; installed local tag qwen2.5:7b. Keep it as the historical baseline, not evidence of a modern-model comparison.
- [x] Imported38 human decisions:36 non-urgent,1 urgent,1 unclear;26 Hebrew,12 English. All remain unassigned pending privacy/scope/family audit.
- [ ] Retrieve additional real candidates with genuine required action and missing timing; do not manufacture rare-class labels or count synthetic data as real.
- [x] Saved the60-message synthetic review page separately. It has blank labels, hides label-bearing IDs, and preserves original wording for first-pass quality assessment.
- [x] Synthetic CSV importer implemented with five fixture tests. Partial review cannot pass the numeric gate; relabels/exclusions reduce agreement; scaling still requires family/semantic audit. No synthetic human review has been imported yet.


### Additional real-message search,30Dec2026

- [x] Targeted recent-window search found no new action-related candidates beyond the first intake.
- [x] Searched six older2026 windows excluding all reserved evaluation dates using date metadata only;17 hits reduced to7 review candidates across5 provisional subject families. No reserved message bodies inspected.
- [x] Saved ActionSignal_Additional_Real_Review.html (6 English,1 Hebrew) with blank labels and privacy checks. Labels and family independence remain unverified.
- [x] Assistant reviewed the seven-message batch under delegated authorization. Labels remain provisional AI annotations; family audit and independent human confirmation are still required before treating them as final human gold.

### Actual fine-tuning pilot,30Dec2026

- [x] Completed two full-weight GLiClass runs on the historical reviewed15 examples per arm, fixed five epochs and seed42. Both checkpoints saved and reload verified.
- [x] Evaluated only the36 previously seen development messages. Macro-F1: pretrained0.4602, general fine-tuned0.4593, targeted fine-tuned0.3978. No targeted improvement demonstrated.
- [x] Published aggregate metrics/configuration and six loader guard tests. Private predictions and checkpoints remain local. See docs/gliclass_development_pilot.md.
- [ ] The larger approved dataset, three-seed final training and independent locked evaluation remain pending. Modern Qwen development comparisons were subsequently completed below. This exploratory pilot does not complete final evaluation requirements.

### Three-family development comparison,30Dec2026

- [x] Ran pinned Qwen3-4B zero-shot and fixed three-shot classification on the same36 historical development messages. Macro-F1:0.3298 zero-shot,0.6103 three-shot;36/36 valid outputs per variant.
- [x] Reran both TF-IDF arms on identical source hashes and input fields. Published an aggregate comparison with GLiClass, per-class errors and27 Hebrew/9 English slices.
- [x] Qwen few-shot examples are three fixed historical approved synthetic training messages, all Hebrew; no held-out or new real message was used as an example.
- [ ] These runs establish three model families and actual fine-tuning at pilot scale only. The2,400-message target, broader real data, controlled final ablations, seed uncertainty and locked final evaluation remain unfinished.
- [ ] Urgent recall is still only3/6 for Qwen three-shot despite its higher overall macro-F1. Do not present this as a reliable notification product.

### Extraction ablation and uncertainty,30Dec2026

- [x] Ran Qwen zero-shot fact extraction plus the existing fixed policy on36 historical development messages.24/36 correct; macro-F1=0.6421;3 invalid extractions counted as errors.
- [x] Recorded structural failures separately:2 nonliteral evidence spans and1 deadline/evidence mismatch. Semantic extraction accuracy is unmeasured without human fact annotations.
- [x] Added paired source-family bootstrap tooling and5,000-draw descriptive development intervals. Extraction minus three-shot interval spans[-0.1915,0.2586]; no reliable winner claim.
- [x] Added14 fixture tests;75 total tests pass. Public aggregate report contains no email text or evidence spans. See docs/extraction_development_ablation.md.
- [ ] Final real-data family audit, seed variation, locked evaluation and human error attribution still required. The new analysis is development-only.

### Intake family screening and review tooling,30Dec2026

- [x] Screened45 pending real candidates against36 seen development rows without reading the9 reserved candidates. Found1 possible seen-family link and3 privacy/encoding flags. No labels or splits changed.
- [x] Recorded32 provisional components for the45 pending candidates. These are not confirmed independent families. Aggregate source/runner hashes are in results/final_family_audit_summary.json.
- [x] Seven new family-audit tests pass;82 total tests pass.
- [x] Partially exercised the synthetic review UI using isolated fixtures: loading, read-only fields and export guards work. User stopped Computer Use; no browser testing resumed.
- [ ] CSV download/reload/import round trip and real-review UI remain unverified. See docs/review_ui_verification.md.
- [ ] Resolve private flags and family links, finish human reviews, and compare reserved families before final split freeze. All45 pending messages remain unassigned.

### Delegated review completed,30Dec2026

- [x] Accepted60 AI-reviewed new synthetic training messages,30 per arm, with2 separately logged wording corrections. Total new accepted target progress:60/2,400; historical210 remain separate.
- [x] Recorded7 provisional real labels and removed identified security/tracking markers in a separate private copy. No real data used for generation or training.
- [x] Added explicit training-only AI-synthetic opt-in and provenance guards.91 tests pass; AI real/evaluation labels remain rejected by the training loader.
- [ ] Expand the remaining2,340 synthetic messages after the real-first source review. Large generation is paused at Daniel's request; the two earlier review CSVs are no longer a blocker.

### Real-first source expansion,30Dec2026

- [x] Downloaded and screened NUS;488 sampled candidates from80 contributors after excluding India/unknown metadata and exact duplicates. Assistant read30 for suitability; no urgency labels accepted.
- [x] Downloaded3,655 Enron intent sentences with source hashes. They are auxiliary sentence data, not3,655 independent notification examples or urgency gold.
- [x] Reviewed30 complete emails from an initial Enron prefix:12 candidate notices,16 needing thread/context review,2 scope exclusions. Source is development-exposed, not final-test independent.
- [x] Prepared a local redacted copy;59 matched items replaced in14 rows. This does not grant privacy approval or permission to publish email text.
- [x]103 tests pass, including archive deduplication/exposure, incomplete-source gating, specific truncated-tail handling and privacy-copy safeguards.
- [x] Completed broader cached-prefix screening:314,027 entries inspected;500 candidates from89 mailboxes; zero exact pilot overlaps and zero approved urgency labels. Separate privacy review copy prepared; no source text published.
- [ ] Finish scope/family/privacy review and determine a usable public diagnostic subset. All500 sender dates remain distinct from unverified receipt times.
- [x] Assistant reviewed40 of the500:30 provisional labels (2 urgent,14 non-urgent,14 unclear),9 exclusions,1 timing hold. Both urgent rows share one provisional family. All40 are development-exposed; no new human gold or public-release approval.
- [x] Assistant reviewed60 NUS SMS from35 contributors:43 provisional labels (8 urgent,15 non-urgent,20 unclear),14 exclusions,3 holds. Urgent rows span8 contributors, not verified independent templates.
- [x] Combined public semantic review:100 messages,73 provisional AI labels (10 urgent,29 non-urgent,34 unclear),23 exclusions,4 holds. Exposure ledgers preserve the distinction from final evaluation. No new human gold labels or training eligibility.
- [x] Second SMS batch adds80 reviewed rows; a separate scope revision retains9 previously excluded intact personal messages as non-urgent. Original decisions preserved. Current combined totals:180 reviewed,157 provisional labels (17 urgent,76 non-urgent,64 unclear),17 exclusions,6 holds.
- [x] Automated grouping screen on157 labeled rows:155 provisional wording components, not confirmed independent families. SMS labels span51 contributors;15 urgent SMS span14 contributors. One residual identifier and missing receipt times remain flagged.
- [x] Published text-free public-source annotation metadata and provenance manifest. No private email or message bodies included; all labels explicitly AI/provisional/development-exposed.
- [ ] Resolve whether same-day cancellations count as urgent through immediate plan changes. Question is pending with Daniel; no historical policy or labels changed.
- [ ] Obtain human review for any final gold evaluation labels. Assistant source/scope reviews remain explicitly AI reviews.
- [x] Audited existing private human-review readiness:38 rows (36 non-urgent,1 urgent,1 unclear),27 provisional groups,1 seen-development family flag and1 encoding flag. No labels, splits or human statuses promoted; no new evaluation. See `real_evaluation_readiness.md` and `results/real_evaluation_readiness.json`.
- [ ] Strengthen rare-class human evaluation evidence before claiming reliable urgent/unclear performance. Hypothetical quarantine of the two flagged rows still leaves only1 urgent and1 unclear.
- [x] NUS intake now carries development exposure by ID and normalized body hash. Fresh screening preserves the same488 IDs/order and marks all170 viewed rows.104 tests pass; the remaining unflagged rows are not thereby proven independent. Aggregate: `results/nus_exposure_refresh_summary.json`.
- [x] Completed six GLiClass full-weight pilot runs on existing AI-reviewed30/arm, seeds42/123/2026, five epochs and30 updates each. All checkpoints reload verified. Mean development macro-F1:general0.4964 (sampleSD0.0443), targeted0.5348 (SD0.0461); targeted higher in all three pairs. This is reused36-row development evidence, not final-test confirmation or the2400-row experiment. See `docs/reviewed_pilot_multiseed.md`.
- [x] Matched TF-IDF pilot on identical training/evaluation hashes, three seeds:general macro-F1 0.4333, targeted0.3683 (identical across seeds with the effectively deterministic solver). Targeted helps GLiClass but hurts TF-IDF in this small pilot; no universal augmentation benefit claimed.105 tests pass after strengthening AI-training attribution/eligibility guards. See `docs/reviewed_pilot_model_comparison.md`.
- [x] Completed receipt-masking development ablation across all three targeted checkpoints. Full-input controls reproduce original predicted labels exactly. Hiding receipt time changes11/6/6 predictions and mean macro-F1 from0.5348 to0.5074; hurts two seeds, slightly helps one.106 tests pass. This is input sensitivity on reused development data, not proof of date reasoning; dedicated temporal contrast benchmark remains outstanding. See `docs/receipt_masking_development_ablation.md`.
- [x] Reviewed12 additional brief-guided local Qwen drafts:3 English unchanged,3 English repaired,6 adapted into Hebrew.6/arm,2/class/arm, no exact duplicates against the earlier60. Cumulative new accepted synthetic72; human approvals0. Method differs from the first60 and must be tracked as a separate matched stratum. Unattended bulk generation remains unsuitable;2328 further accepted rows needed for the2400 target. See `docs/briefed_generation_pilot.md`.
- [x] Prepared private label-blind review page for60 fresh public candidates (20 NUS contributors,40 Enron mailboxes), excluding previously viewed source groups and automated family matches. Reserved IDs locally; no model evaluation or semantic assistant labels. Page supports partial CSV export, notes, privacy checks and autosave; Node fixture logic checks passed. Saved for Daniel; human decisions and final grouping remain pending. See `docs/fresh_public_human_review.md`.
- [x] Added dedicated fresh-review CSV importer: validates source hash/schema/IDs, unknown receipt times, reviewer/reason/privacy, preserves edited text, retains deferred/excluded decisions without labels and assigns no test/training status.113 Python tests plus Node UI checks pass. No new human decisions imported; waiting for Daniel's actual CSV.
- [x] Built a16-slide English evidence draft,16-page PDF backup and Hebrew speaking notes with a15-minute plan. Includes actual pilot comparisons, seed variation, masking ablation, confusion matrix, uncertainty and explicit incomplete gates. Verified page/slide counts, Hebrew notes and in-bounds shapes; inspected rendered charts/tables. Saved for Daniel; this is not the final submission package. See `docs/final_evidence_draft.md`.
- [x] Added60 assistant-authored/self-reviewed synthetic rows,30/arm, matched by class/language/domain; no exact or cross-family Dice>=0.85 duplicate flags against the earlier72. New accepted total132 (66/arm),2268 remaining. Published cumulative inventory excludes historical/imported data; no retraining on the new batch. Refreshed README/START_HERE to remove stale training-pending and midterm-freeze claims. See `docs/assistant_expansion_batch2.md`.
- [x] Added60 absolute-deadline examples with action required in both urgent/non-urgent classes; deadlines24h/144h after receipt. All10 targeted pairs differ only by date;60 authored-fact labels agree with the policy engine. Balance, duplicate and training guards pass. New total192 (96/arm),2208 remaining; no new model scores. See `docs/assistant_deadline_batch3.md`.

- [x] Added120 varied-cutoff synthetic training examples,60/arm, including8 exactly at the inclusive48h threshold. All120 authored-fact labels agree with the policy; no exact/cross-family Dice>=0.85 flags against prior192. Cumulative312 (156/arm),2088 remaining. AI self-review only; no new model scores. See `docs/assistant_boundary_batch4.md`.

- [x] Completed24-row/four-situation synthetic temporal diagnostic on all six unchanged GLiClass pilot checkpoints: zero correct49h-to48h transitions and zero missing-receipt labels. Unchanged Qwen extraction-plus-policy gets23/24 correct, all four transitions/missing-receipt cases correct, one Hebrew optionality false alarm. Diagnostic is development-exposed, AI-authored, not human gold or real-test accuracy. Original predictions preserved; reporting-only memory-field error repaired offline without inference retries.116 tests pass. See `docs/temporal_diagnostic_v1.md`.

- [x] Follow-up real-source search downloaded and audited the Sappelli Enron annotation CSV (1145rows/1120IDs), finding112 non-repeated IDs with concordant immediate-reply annotations. These are retrieval leads only: authoritative body mapping/codebook pending, no accepted real messages or urgency labels. Rejected event-only/randomized-text/mobile-forum sources for the core task; documented recent PersoNo prior work. See `docs/real_source_followup.md`.

- [x] Resolved all112 selected Sappelli annotation IDs against the maintainer SQL release (252759 message rows), without executing SQL. Cross-checked exact mailserver IDs in the CMU prefix:53 eligible matches,45 body differences,8 seen/reserved-mailbox cases, zero fresh evaluation candidates. All SQL-source bodies stay local/unreviewed; no annotation transfer or accepted-label increase.121 tests pass. See `docs/sappelli_message_matching.md`.

- [x] Completed a separate13-message AI scope review of overlap-screened SQL-source Enron messages:4 provisional non-urgent,6 unclear,3 context/thread holds,0 urgent. All13 development-exposed and forbidden training/generation; no human gold added. Cross-release intake now propagates exposure through mailserver Message-ID even when bodies differ.122 tests pass; full archive not rescanned. See `docs/sappelli_scope_review.md`.
