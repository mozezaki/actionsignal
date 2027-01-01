# Final-presentation evidence draft

**1 January refresh completed:** the saved 18-slide PPTX/PDF (16 main slides plus two optional Q&A appendices) and Hebrew notes cover 2,400 synthetic rows, 99 assistant-reviewed email candidates, and the completed 1,200-per-arm development experiments. GLiClass mean macro-F1 is 0.423 general / 0.411 targeted; TF-IDF is 0.391 / 0.411. Earlier 30/156-per-arm evidence remains visible. This is not an independent final-test result.

The unchanged temporal diagnostic shows only 0-1 of four correct deadline transitions across the latest GLiClass runs, zero correct missing-receipt cases, and no fully correct six-variant family. The extraction-plus-policy comparison is retained with its separate diagnostic and development limitations.

Verification: 18 PPTX slides, 18 PDF page objects, Hebrew notes on every slide, 900-second timing, source hashes checked, no shape outside the slide bounds, and key result/diagnostic/submission slides visually inspected. The saved files retain their Library identities at version 3. Native PowerPoint rendering remains untested; the PDF is produced from the shared slide specification rather than PowerPoint rendering.

The talk covers the task, actual synthetic examples, provenance, generation method/repetition, three models, training settings, results, diagnostics, errors, uncertainty and remaining gates. AI labels are not presented as independent human gold. The final version still needs the real-data lock and approved qualitative prediction examples. Private message bodies are not read by the builder or included in these artifacts.

Reproduce with `requirements-presentation.txt`, aggregate results and the repository's dependencies:

```powershell
python src/build_final_evidence_draft.py --out <fresh-output-directory>
```

PPTX titles, tables and body text are editable; charts are embedded images. Source and artifact hashes are in `results/final_evidence_draft_manifest.json`. Earlier midterm artifacts remain unchanged.


The main talk remains 900 seconds. Appendix A presents recorded synthetic prediction counts and an extraction failure; Appendix B diagrams the alternative pipelines. Hebrew appendix notes explicitly sit outside the 15-minute budget. All source and output hashes were checked, both appendices visually inspected, and the Windows JSON reader was made explicitly UTF-8.
