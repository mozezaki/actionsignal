# Post-hoc parser replay release - 1 January 2027

This update diagnoses evidence-format failures and records a separate whitespace-only replay. The original four-condition Qwen report, raw responses, predictions and labels are unchanged. No source bodies, quotes, row IDs or private SMS database are published. No new messages are added to the inventory.

Reviewed publication list:

- `.github/workflows/checks.yml`
- `README.md`
- `src/audit_qwen_extraction_failures.py`
- `src/evaluate_whitespace_parser_ablation.py`
- `src/check_whitespace_ablation.py`
- `src/build_final_evidence_draft.py`
- `tests/test_extraction_quote_audit.py`
- `tests/test_whitespace_parser.py`
- `results/qwen_extraction_quote_audit.json`
- `results/qwen_whitespace_parser_plan.json`
- `results/qwen_whitespace_parser_ablation.json`
- `results/final_evidence_draft_manifest.json`
- `results/final_evidence_draft_manifest_v10.json`
- `docs/qwen_whitespace_parser_ablation.md`
- `docs/whitespace_replay_release_20270101.md`
- `docs/final_evidence_draft.md`
- `docs/ActionSignal_Final_Checklist.md`
- `presentation/final_evidence/ActionSignal_Final_Evidence_Draft.pptx`
- `presentation/final_evidence/ActionSignal_Final_Evidence_Draft.pdf`
- `presentation/final_evidence/ActionSignal_Hebrew_Speaking_Notes_Draft.html`

Validation: 202 tests pass; the unchanged four-variant comparison and new aggregate replay check pass. The refreshed bundle has 18 slides/pages and a 900-second main talk with two optional appendices. Appendix B now explains the post-hoc improvement; its rendered table was visually checked. The pipeline remains in the README. Native PowerPoint rendering and independent human-gold evaluation remain unverified.

The replay contract was written after the original errors and format audit were known and before replay scoring. This is an adaptive development improvement, not a new independent test or a replacement for the original score. All 468 formerly valid predictions were preserved.
