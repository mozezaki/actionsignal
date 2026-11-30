# Three-week execution plan
Owner: Daniel. Assumed review around 21 December 2026, based on "in three weeks"; exact class date and presentation duration remain unconfirmed.

| Period | Deliverable | Exit check |
|---|---|---|
| 30 Nov–6 Dec | GitHub repo, local generator, reviewed pilot, label rules, evaluation-source decision, three-paper notes | Daniel can explain each label and one logged generation; credible evaluation source or explicit scope revision |
| 7–13 Dec | Expand only after pilot review; generic and targeted arms with matched counts; TF-IDF baseline; shared independent validation; EDA and error analysis | Reproducible commands, actual model metrics, provenance and rejected-sample counts; no train/validation group overlap |
| 14–18 Dec | Add small encoder or prompted comparison if data is ready; repeat controlled experiment across seeds; analyze target confusions and tradeoffs | Report per-class F1, macro-F1, confusion matrices, counts, uncertainty/limitations |
| 19–20 Dec | Freeze midterm outputs, prepare five slides and rehearse | Every number traceable; explain generation, labels, split choices and one failure without reading |
| Approx. 21 Dec | Midterm review | Demonstrate actual progress; clearly separate completed results from final-project plans |

## Scope decisions
- Keep nine event labels; English only initially. Urgency prediction and multilingual expansion are deferred.
- Begin with 90 generated training examples per arm plus pilot validation, not thousands.
- Review all small-pilot examples. Expansion is conditional on quality and time.
- Use common independent validation for comparing arms. Source-derived groups, not random rows, determine splits.
- Aim for a real development set and a separate frozen real test set; sample counts in experiment.md are targets, not acquired data.
- By 6 December, if a permissible real-data source is unavailable, tell the professor and explicitly narrow the claim to synthetic challenge-set robustness. Never rename synthetic data as real.
- A stronger model is secondary to valid data and a reproducible baseline.

## Five-slide midterm structure
1. Problem, specific confusion, research question and response to feedback.
2. Nine labels, generation method and three-paper comparison.
3. Acquired dataset, review, split design and EDA findings.
4. Actual baseline/controlled results and concrete error cases.
5. Remaining work, risks and dated milestones.
Only populate results with executed reviewed-data experiments. Current fixture scores belong to a development note, not the main efficacy claim.

## First explanation exercise
"Your payment failed yesterday but succeeded on retry" is routine_financial under the latest-state rule. "Your payment failed; update your card" is failed_payment. Explain what changed, why near-identical texts can carry different labels, and why related variants must remain in one split.

