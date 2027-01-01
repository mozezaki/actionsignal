# ActionSignal — active final phase

Finish by **9 January 2027**. Repository: https://github.com/mozezaki/actionsignal

1. Use [the working checklist](docs/ActionSignal_Final_Checklist.md) for completion gates.
2. Read [the current README](README.md) and [synthetic inventory](results/new_synthetic_inventory.json). The new count is2,400; see [the generation and repetition report](docs/dataset_expansion_2400.md). Of these,2,088 are controlled template instantiations, not individually reviewed independent messages.
3. All99 supplied email candidates have received delegated assistant review:7urgent,43non-urgent,43unclear,6policy holds. Private texts stay local. These are AI annotations, not human gold; reserved fresh candidates remain untouched.
4. Read the [expanded 156-per-arm experiment](docs/matched156_model_comparison.md). The earlier312 rows were tested with three seeds; the new2,400-row bundle has not yet been trained. Average development results declined; prioritize real validation and error diagnosis before further scale-up. Preserve the original30/arm results separately.
5. Use [the refreshed presentation evidence draft](docs/final_evidence_draft.md) for review. It now includes312 rows, the expanded comparison, fixed-update ablation and temporal diagnostic. It remains a draft: real review and independent final evaluation are still pending.

The additional38 human decisions are not a locked test, and the157 public real AI labels are not human gold. Policy, privacy and group checks still apply. The pending cancellation question remains unresolved.

Historical midterm files remain available through the README. The instruction to freeze experiments for the midterm is obsolete. Keep all real bodies and private model outputs out of public GitHub commits.
