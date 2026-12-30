# Starting the final pipeline

The final work is tracked in [ActionSignal_Final_Checklist.md](ActionSignal_Final_Checklist.md). Existing midterm scores are historical development evidence. No final model has been trained yet.

These initial tools use Python's standard library and preserve candidate/approved distinctions.

```powershell
python src/import_notifai_final.py --out data/external/notifai_final_v1
python src/plan_final_generation.py --out data/generated/final_v1/generation_specs.jsonl
python -m unittest discover -s tests -v
```

The importer downloads a pinned source and records hashes. It does not map priority to urgency or invent receipt times. A repeated import requires a fresh destination. The planner creates 2,400 specifications, not message text.

After starting local Ollama and selecting an installed model, run the 60-message generation pilot:

```powershell
python src/generate_final_pilot.py --specs data/generated/final_v1/generation_specs.jsonl --model YOUR_INSTALLED_LOCAL_MODEL --run runs/api/final_generation_pilot
```

Replace the model placeholder with an installed local tag. The runner saves its actual model digest, options, requests and responses, processes three rows per call, rejects malformed output, and resumes completed groups only when run settings match. It never sends private notifications and never marks machine-generated labels human-approved. It has been syntax-checked; actual generation remains blocked until the local server is available. Human semantic review must precede scaling beyond the pilot.

`action_policy.py` is an experimental deterministic decision layer over extracted facts. Its unit tests cover time boundaries, optionality and missing information. It does not extract those facts from natural language yet; it is not a finished model or a measured improvement.

For a private candidate JSONL, build a browser review page with:

```powershell
python src/build_final_review.py --data data/private/final_mail_candidates_20261230.jsonl --out reports/final/ActionSignal_Real_Review.html
```

This particular intake excludes messages before 21 December 2026 to avoid the earlier collection window. The page is offline, starts with blank labels, allows redaction/editing, and exports CSV. CSV formula-sensitive strings are prefixed with an apostrophe; the importer decodes this safeguard and checks IDs, source hashes, receipt times, decisions, and privacy confirmation. An export is a human decision record, not automatic acceptance into the final test.

After Daniel exports the reviewed CSV, import it into a fresh private output:

```powershell
python src/import_final_review.py --source data/private/final_mail_candidates_20261230.jsonl --csv PATH_TO_REVIEWED_CSV --reviewer Daniel --out data/private/final_review_round1.jsonl
```

Partial reviews are supported. Duplicate IDs, changed source metadata, blank labels, and included messages lacking privacy confirmation are rejected. Edited text and exclusions are preserved. Every imported row remains unassigned and ineligible for training until scope, family overlap, and split audits are complete. Six fixture tests pass; no real human decisions have been imported yet. Retain the original CSV privately as the audit record. The export format cannot distinguish an intentionally typed apostrophe immediately before a formula character from its serialization escape; check any such rare edit against the original review.

Do not publish private source data, generated review pages, or email identifiers. Public-source candidates also stay quarantined until language, scope, labels, semantic duplicates and attribution have been reviewed.

## Modern-model hardware smoke test

Use an isolated project environment; do not install over another project's dependencies.
The initial CUDA installation uses the official PyTorch cu128 wheel index. GLiClass is
pinned to version0.1.22. The model snapshot remains pinned in config/final_models.json.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install torch==2.11.0 --index-url https://download.pytorch.org/whl/cu128
.\.venv\Scripts\python.exe -m pip install -r requirements-models-lock.txt
.\.venv\Scripts\python.exe src/smoke_gliclass.py --out results/gliclass_smoke.json
```

The script performs one AdamW update on six authored English/Hebrew fixtures,
checks finite losses/gradients and changed weights, and records versions, GPU,
time and peak allocated memory. It does not use real data, save a trained checkpoint,
or measure research accuracy. The smoke test passed on30Dec2026: one update,101 small parameter tensors changed,
11.77seconds and2.88GB peak allocated memory. This excludes download/loading time
and does not estimate full-run performance. `results/gliclass_smoke.json` records
the evidence. Use a new output filename when repeating; earlier reports are protected.
The selected GLiClass checkpoint has a multilingual DeBERTa backbone; distinguish
its classifier release from the age of the backbone in the presentation.


### Setup issues resolved

The environment required `socksio` for its configured proxy; it is included in the lockfile.
GLiClass0.1.22's collator leaves input tensors on CPU in this path, so the runner explicitly
moves them to CUDA. Its single-label loss starts with num_labels=-1, so the runner sets
model.model.num_labels=3 and verifies both target order and logits shape before backpropagation.
The first attempts failed before completing an optimizer step; only the saved successful
smoke report counts as evidence. No package source files were patched.

The library emitted a generic AutoTokenizer/config model-type warning and a deprecated
return-dict warning. The successful fixture run checks execution and class mapping, not
semantic adequacy. Actual validation and checkpoint save/reload checks remain required
before final experiments. Full fine-tuning on approved data has not happened yet.


## Direct local Qwen generation fallback

`src/generate_hf_pilot.py` runs the pinned Qwen3-4B-Instruct-2507 snapshot through
Transformers on CUDA. It needs no Ollama server or paid API. The dependency lock
includes Accelerate. Model weights are downloaded from the public Hugging Face
snapshot, then inference stays on this computer.

```powershell
.\.venv\Scripts\python.exe src/generate_hf_pilot.py --specs data/generated/final_v1/generation_specs.jsonl --run runs/api/final_hf_pilot_v1 --max-groups 1
```

After the first structural smoke batch passes, omit `--max-groups 1` to resume the
remaining fixed pilot groups. The runner caps the plan at60 candidates, records
the complete prompts/outputs, model revision, package versions, settings, seed,
time, memory, and runner hash. Resuming with changed settings or code is rejected;
use a new run directory and preserve prior attempts. A failed structural check
saves its raw response before stopping. No held-out notifications enter the prompts.
All successful rows remain proposed labels with training_eligible=false.

This backend uses sampling followed by validation, not Ollama's constrained JSON
schema decoder. Record that distinction if comparing generation attempts. Seven
fixture tests cover structural rejection and preservation of unapproved status.
Human semantic review of all60 candidates is still required before scaling.


Generation audit on30Dec2026: the first Qwen3-4B direct Hebrew batches were rejected
by assistant quality screening for unnatural language and a label-policy error.
An English-draft trial saved18 structurally valid rows, then stopped on a nonliteral
evidence quote. Spot checks also found near-duplicate wording and ambiguous labels.
No row is human-approved or training-eligible. See results/generation_pilot_quality.json.
Do not resume old manifests after runner changes; the hash guard intentionally rejects them.

A separate tiny native-language trial now supports `--model Qwen/Qwen3.5-4B`, pinned
in config/final_models.json. It uses the official text-only Qwen3_5ForCausalLM loader,
standard PyTorch attention, optional hub kernels disabled, and thinking disabled.
This is a generator candidate, not an accepted replacement or a measured classifier.
The `--english-drafts` option remains an experimental fallback: Hebrew-target rows
are marked translation_required and must not be counted as Hebrew training data.


## Current review pilot: assistant-authored native messages

The Qwen3.5 tiny trial also failed format/language screening. It is not selected as
the production generator. A separate60-message native Hebrew/English pilot was
written interactively by the assistant, with30 per arm and10 per class per arm.
Its provenance and hashes are in data/generated/final_assistant_pilot_v1/manifest.json.
This is a new generation method, not a repair or continuation of the local-model runs.
It has no exposed generation seed or model revision; preserve the exact artifacts
and report that limitation. No real or held-out notification text was used.

The page presents blank labels without displaying internal label-bearing IDs.
Message wording is read-only so first-pass exclusions are measurable. Exported CSV
uses quality_checked, rather than the real-message page's privacy_checked field.
The synthetic review CSV uses its own importer; do not send it through
the real-message importer. Human approval and scaling remain pending.

```powershell
python src/build_synthetic_review.py --data data/generated/final_assistant_pilot_v1/candidates.jsonl --out reports/final/ActionSignal_Synthetic_Pilot_Review.html
```

The builder refuses to overwrite an existing output. Source/JavaScript syntax checks
passed; the page has not yet been interactively exercised in a browser.

After the synthetic review CSV is returned:

```powershell
python src/import_synthetic_review.py --source data/synthetic/final_assistant_pilot_v1/candidates.jsonl --csv PATH_TO_SYNTHETIC_REVIEW_CSV --reviewer Daniel --run data/private/synthetic_review_round1
```

The importer checks the source hash, IDs, original wording, receipt times and quality
confirmation. It preserves exclusions and corrected labels. Partial exports are
accepted as progress, but cannot pass the pilot gate. The numeric screen requires
all60 reviewed and at least27 of30 unchanged proposed labels accepted in each arm.
Relabels and exclusions do not count as first-pass agreement. Even a numeric pass
does not authorize scaling: inspect systematic errors, family coherence and semantic
duplicates first. All imported decisions remain unassigned and training-ineligible.
The destination must be new so earlier review rounds cannot be overwritten.


## Additional older real-message review

The7 selected older candidates use an explicit intake window. Preserve the original
recent-intake default for the first38-message review. For the additional export:

```powershell
python src/import_final_review.py --source data/private/rare_mail_review_candidates_20261230.jsonl --csv PATH_TO_ADDITIONAL_REAL_CSV --reviewer Daniel --min-received-at 2026-01-01T00:00:00Z --out data/private/additional_real_review_round1.jsonl
```

The selected source was built from six date windows excluding reserved evaluation
dates. This prevents direct reuse of reserved messages, but not family overlap;
that audit is still required. The review page's export filename is
ActionSignal_Additional_Real_Decisions.csv. All emails and review files remain private.
