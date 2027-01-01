# Final-presentation evidence draft

The 1 January refresh contains 18 slides: 16 main slides planned for 900 seconds and two optional question appendices. English PPTX/PDF and Hebrew speaking notes now cover **2,698 real-source messages** (706 full-text assistant labels and 1,992 model suggestions), 2,400 frozen synthetic training rows and 600 separate extension candidates.

The main results use the **same 594 assistant-labeled references in 135 groups** for twelve TF-IDF/GLiClass runs and four fixed Qwen variants. These measure AI-reference agreement, not independent human-gold accuracy. Historical 36-message results remain separate controls; all required historical predictions reproduced.

GLiClass mean agreement macro-F1 is 0.345 general / 0.361 targeted, with inconsistent effects across seeds. Qwen3 zero-shot / three-shot / extraction-policy scored 0.521 / 0.625 / 0.602; Qwen3.5 zero-shot scored 0.627. Extraction has 126 validation failures, kept in the score. The small observed Qwen3.5 advantage over three-shot is not an established superiority claim; Qwen3.5's source-screening role creates possible annotation-family bias.

The talk explains generation and repetition, actual synthetic examples, review provenance, training settings, paired uncertainty, truncation, invalid outputs and remaining gates. The separate 24-row timing diagnostic is explicitly synthetic. No real-message bodies or private per-row predictions are included. The builder reads public aggregate results and authored synthetic examples only.

Verification: 202 unit tests passed; the four-variant aggregate checker validated all class metrics, provenance and nine paired comparisons. The bundle checker confirmed 18 PPTX slides, 18 PDF pages, Hebrew notes on every slide, 900-second timing, source/artifact hashes and shape bounds. Revised inventory/baseline slides and the final Qwen table, confusion matrix and conclusion were visually inspected. Native PowerPoint rendering remains untested: the PDF comes from the shared slide specification, not PowerPoint rendering.

## Files and reproduction

- [English slides](../presentation/final_evidence/ActionSignal_Final_Evidence_Draft.pptx)
- [English PDF](../presentation/final_evidence/ActionSignal_Final_Evidence_Draft.pdf)
- [Hebrew speaking notes](../presentation/final_evidence/ActionSignal_Hebrew_Speaking_Notes_Draft.html)
- [45-minute preparation guide](presentation_rehearsal.md)

Install `requirements-presentation.txt` and the repository dependencies, then run:

```powershell
python src/check_qwen_expanded_agreement.py
python src/build_final_evidence_draft.py --out <fresh-output-directory>
python src/check_presentation_bundle.py --bundle <fresh-output-directory>
```

PPTX titles, tables and body text are editable; charts are embedded images. Source and artifact hashes are in `results/final_evidence_draft_manifest.json`; the previous manifest is preserved as `results/final_evidence_draft_manifest_v10.json`. Midterm artifacts remain unchanged.

These remain evidence drafts. Independent human labels, native Hebrew coverage, policy/group freeze and source-release rights remain unfinished. No simulated timestamp experiment or independent final-test result is claimed. The original proposal artifact has not been located in the current repository.

Appendix B now presents the separate post-hoc whitespace-parser replay: 126 to 40 invalid outputs and agreement macro-F1 0.602 to 0.671, with all 468 previously valid predictions unchanged. The main fixed-protocol table retains its original scores. The replay was selected after error inspection and is not independent validation. Its public checker and nine additional fixture tests pass. The 18-slide / 900-second structure is unchanged; the alternative-model pipeline remains in the README. See [the full audit and limitations](qwen_whitespace_parser_ablation.md).
