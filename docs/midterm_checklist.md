# Midterm evidence checklist
Reference: https://www.apartsin.com/teaching/guides/midterm-presentation.html
Owner: Daniel. Review in three weeks, approximately 21 December 2026; exact date and duration unconfirmed. See three_week_plan.md for dated milestones. Relative sessions below describe work order.

| Evidence | Current status | Next deliverable | Target | Fallback |
|---|---|---|---|---|
| Refined problem and feedback response | Drafted | Explain two specific event confusions | Session 1 | Narrow unsupported labels |
| Three-paper comparison | Initial review | Read and explain methods, limitations | Session 2 | Focus on directly relevant sections |
| Data generation | Manual prompt prototype; API runner prepared | API pilot with raw request/response logs | Session 2 | Local compatible model or course API |
| Human data review | Pending | Review queue with corrections and realism flags | Session 2 | Smaller fully reviewed batch |
| EDA | Script and pilot diagnostics | Review findings and rerun on API batch | Session 3 | Small, explicitly provisional EDA |
| Credible trained baseline | Implementation prepared; environment dependent | TF-IDF logistic regression in Colab | Session 3 | Report rules only as preliminary, not sufficient |
| Measurable results and errors | Smoke results only | Reviewed-data results with false positives/negatives | Session 4 | Show honest partial results and blockers |
| Real evaluation | No real examples collected | Consented/redacted examples; group split | Before midterm | Revise scope rather than fake real data |
| Final models | Planned | DistilBERT plus prompted baseline, same evaluation | After pilot | Keep trained linear baseline while resolving compute |
| Presentation/repository | Not ready | Figures, concise slides, reproducible GitHub repo | 2 days before review | Present limitations honestly |

## Explain these without reading slides
1. How can a payment message contain the word "failed" but be routine?
2. Why must both members of a contrast pair stay in the same split?
3. What does TF-IDF learn from training text, and why must it not fit on test text?
4. What does logistic regression learn, and how is it different from an LLM?
5. Why compare equal class counts and dataset size?
6. Why is a synthetic validation score not evidence of real-world quality?
7. What did you personally check, reject or change?
8. What result would disprove the targeted-generation hypothesis?

First exercise: independently label a failed charge, a resolved failed charge, and a refund rejection. Explain the decisive phrase for each.

