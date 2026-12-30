# Unapproved synthetic review pilot

60 fictional, assistant-authored notifications:30 per arm,30 Hebrew and30 English,
10 proposed examples per class in each arm. These are candidates, not accepted
training or evaluation data. Every label remains null and training_eligible=false.

The general arm uses independent situations; the targeted arm uses related
variants that change deadlines, required action, optionality, or available context.
Keep each scenario family together when eventually splitting data. Do not add
these examples to the locked real test.

`authored_messages.json` preserves the complete authored text. `candidates.jsonl`
adds specification metadata and proposed labels. `manifest.json` records hashes
and provenance. Interactive assistant generation has no exposed exact model
revision or random seed; this limits generation replay, not reproducibility of
later training from the fixed data artifact. No private/held-out messages were used.

Daniel's first-pass review is pending. The failed local Qwen trials are separate
and must not be counted together with this pilot as independent accepted data.
