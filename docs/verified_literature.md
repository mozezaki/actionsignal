# Verified literature comparison — 20 December 2026

| Paper | Task and datasets | Method and metric | Specific result checked in the primary paper | Limitation and decision |
|---|---|---|---|---|
| Kaushik, Hovy & Lipton. **Learning the Difference that Makes a Difference with Counterfactually-Augmented Data**. ICLR 2020. | Sentiment: IMDb original/revised reviews. NLI: SNLI with revised premises or hypotheses. | Human minimal label-changing edits; SVM/NB, recurrent models and BERT. Accuracy. | Table 5, SVM: 3.4k original training gives 85.1% on original / 54.3% on revised reviews. Equal-size 3.4k combined original+revised gives 83.7% / 87.3%. | Robustness can trade off against original-distribution accuracy. Human editing differs from LLM generation. Compare equal-size arms and inspect both successes and failures. |
| Wang & Culotta. **Robustness to Spurious Correlations in Text Classification via Automatically Generated Counterfactuals**. 2020 preprint; AAAI 2021. | Sentiment: IMDb long reviews (IMDB-L), sentence-level IMDb (IMDB-S), Amazon Kindle review sentences. **Not toxicity experiments.** | Statistical matching to identify causal terms, antonym substitutions, logistic regression. Accuracy. | Table 4, IMDB-L: original-only training scores 81.6% original / 61.5% counterfactual. Automatic edits using predicted terms score 74.2% / 74.4%. | Original performance decreases. Antonym edits do not establish action/deadline semantics. Keep linear baseline and verify label-changing edits rather than assuming improvement. |
| Casanueva et al. **Efficient Intent Detection with Dual Sentence Encoders**. 2020. | BANKING77: 77 intents, 13,083 examples; CLINC150 and HWU64. | USE / ConveRT representations with classifier; BERT fixed/tuned comparisons. Accuracy. | Table 3, BANKING77 with 10 examples/intent: USE+ConveRT 85.19%, BERT-tuned 83.42%. Full-data BANKING77: BERT-tuned 93.66%, combined encoders 93.36%. | Efficient encoders do not win every setting. Intent queries are not incoming notifications; multilingual capability and urgency transfer need separate evaluation. |

Primary PDFs and locations:
1. https://arxiv.org/pdf/1909.12434 — Table 5, PDF page 9.
2. https://arxiv.org/pdf/2012.10040 — Sections 5–6 and Table 4, PDF pages 4–6.
3. https://arxiv.org/pdf/2003.04807 — Tables 1 and 3, PDF pages 3–4.

The contribution is a controlled application to action urgency, not the invention of counterfactual augmentation. These papers motivate the design but do not establish that synthetic urgency training will work. The older draft's reference to toxicity for Wang & Culotta was incorrect and is superseded here.

## Recent notification-specific comparison: checked 1 January 2027

[Zheng et al., PersoNo (2025)](https://jyzheng.com/assets/pdf/PersoNo.pdf), arXiv:2508.19622v1, studies personalized notification urgency in mixed reality with 18 participants. Section 4 defines a binary task using a 30-second reply threshold. Its 198 selected text items are presented with assigned sender context; each participant supplies self-labels and interaction observations. The paper reports 81.5% accuracy for an LLM-based approach that models user behavior. This is not a directly comparable baseline for ActionSignal's three-class, required-action/48-hour policy.

ActionSignal therefore does not claim to invent LLM notification classification, personalization or counterfactual augmentation. Its evaluated contribution is a matched bilingual synthetic-training comparison, source-aware real-message analysis and separate temporal diagnostics. It asks whether action/deadline contrasts help, reports negative and seed-dependent findings, and retains `unclear` when the evidence is insufficient. Native Hebrew generalization and independent human-labeled evaluation remain unestablished. Simulated-context augmentation remains proposed, not a completed novelty result.
