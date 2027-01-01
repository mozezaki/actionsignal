# Initial literature and data review
Historical November planning notes follow. The old nine-class financial taxonomy is superseded by urgent / non_urgent / unclear. Use the [verified paper comparison](verified_literature.md), [current checklist](ActionSignal_Final_Checklist.md) and [evaluation evidence map](evaluation_evidence_map.md) for the current task and claims.

Read on 2026-11-30. This is a first review of three influential papers; extend it with recent work before final submission. The technique itself is established.

| Paper | Task / data | Method / metric | Reported result | Limitation and project decision |
|---|---|---|---|---|
| Kaushik, Hovy & Lipton, Learning the Difference that Makes a Difference (ICLR 2020) | Sentiment and NLI; IMDb and SNLI revisions | Human minimal counterfactual edits; classification accuracy | Combined original and revised data improved robustness across those distributions | Human edits, different domains. Reuse minimal-change pairs but verify financial semantics. |
| Wang & Culotta, Robustness to Spurious Correlations (2020 preprint) | Sentiment and text classification with counterfactual evaluation | Identify likely causal terms, antonym edits, linear classifiers; accuracy | Authors report improved counterfactual robustness when mixing original and generated data | Mechanical substitutions may be unnatural. Our generation must preserve coherence and undergo review. |
| Casanueva et al., Efficient Intent Detection with Dual Sentence Encoders (2020) | Banking77 plus other intent datasets | USE / ConveRT representations and classifiers; accuracy | Strong low-data intent results versus BERT comparisons in the paper | Customer queries differ from provider notifications. Do not relabel Banking77 as a real alert test set. |

Primary sources:
- https://arxiv.org/html/1909.12434v2
- https://arxiv.org/html/2012.10040v1
- https://arxiv.org/html/2003.04807v1
- https://huggingface.co/datasets/PolyAI/banking77

## Existing product
SUBSCR describes extracting financial events from authorized email, including renewals and failed charges: https://subscr.org/en . Therefore "classify financial emails" is not a credible novelty claim.
Proposed contribution: a documented nine-class alert taxonomy and controlled, equal-size experiment on two explicit financial event confusions. Whether this is sufficiently distinctive remains to be established; do not claim it is first.

## Real-data search
Searched for financial notification/email datasets with renewal, failed-payment and price-change labels. No directly usable open nine-label notification corpus was verified in this search. This is not proof none exists.
Banking77 is public customer-query intent data; suitable as related work, not a substitute evaluation distribution.
A 2025 financial-email paper reports a private dataset, which does not give us access: https://www.scielo.org.mx/scielo.php?pid=S1665-64232025000100082&script=sci_arttext&tlng=en
Other search hits concerned support tickets, structured billing records or unverified synthetic email data. Their provenance and labels must be checked before use.
Real-message collection is an unresolved dependency, not a completed task.

