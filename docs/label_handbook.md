# Label handbook v1
Input: one English subject/body message about one primary current event. The output is one of nine labels. The model predicts the message's content, not its authenticity.
- **suspicious_activity**: Explicit warning about unusual activity or a request to verify a transaction.
- **subscription_renewal**: An upcoming recurring charge or trial conversion with no explicit price increase.
- **price_increase**: An explicit rise in a price, fee or recurring charge.
- **failed_payment**: A current payment attempt declined or failed; a resolved past failure alone does not qualify.
- **refund_update**: Status of a refund or chargeback, including pending, completed or rejected.
- **low_balance**: An explicit low-balance, overdraft or insufficient-funds risk warning.
- **promotion**: An optional commercial offer or upsell, not a change to an existing obligation.
- **routine_financial**: Financial information without another current alert event, such as a receipt or statement.
- **non_financial**: No personal financial event or offer.

## Boundary rules
- Renewal + an explicit increased price: price_increase.
- A future low-balance risk without a failed transaction: low_balance. A completed failed-payment event with insufficient funds as its reason: failed_payment.
- Refund declined: refund_update, not failed_payment.
- A historical failed payment followed by a successful resolution: routine_financial.
- An existing plan's mandatory price rise is not promotion.
- A routine receipt is not suspicious_activity unless the text explicitly requests transaction verification or reports unusual activity.
- Non-financial security messages such as a password-change confirmation are non_financial.
- Multiple unrelated primary events, missing context or irreducible ambiguity: flag for review and exclude from nine-class supervised training pending adjudication. "Review" is a workflow status, not a tenth trained class.
- "Not failed" can be routine, but unnatural negation should be flagged under realism.

## Human review
In data/review_queue.csv, independently choose corrected_label, mark decision accept/reject, rate realism pass/fail, copy a literal evidence_span, and write reviewer and reason. Never approve the entire batch without reading it.
The AI-written labels are provisional. Every real evaluation example needs a human label. Arrange independent double annotation for 20% if feasible; report actual agreement and who annotated, not an assumed score.

