# Urgency annotation policy v1.1

Approved by Daniel on 20 December 2026 after the first 18-row synthetic review.
This clarifies the active three-class task. It does not retroactively change
the frozen v2 training runs or the 15-message development scores.

1. Read the message at its receipt time, including subject/context when available.
2. Explicitly optional participation, confirmations, resolved events, or explicit
   no-action notices are non_urgent. A nearby deadline alone does not override
   explicit optionality. Do not infer personal interest that the input lacks.
3. Required action within 48 hours, or a direct immediate/ASAP action request,
   is urgent. “Add the signature as soon as possible” is urgent under this
   operational policy. ASAP is not interpreted as a measured numeric deadline.
4. Required action with a clearly later deadline (>48 hours) is non_urgent.
5. If timing or context is insufficient and the immediate/ASAP rule does not
   apply, use unclear. A payment failure without a deadline is an example.

Explicit optionality and no-action wording take precedence over generic urgency
language. Contradictory or unintelligible synthetic messages should be flagged
for review, not silently forced into a class. Unclear is a valid label, not a
rejection or missing annotation.

Examples approved during adjudication:
- Signature required ASAP: urgent (AI proposal unclear overridden).
- Optional registration closes tonight: non_urgent.
- Workshop cancelled; no attendance or contact needed: non_urgent.

Original CSV and first-pass judgments remain preserved. Adjudication changes two
human labels, retains the human urgent label for ASAP, and resolves all three
disagreements. Report 15/18 first-pass agreement separately from 17/18 agreement
after discussion. Only 18 of the 180 synthetic examples have human review.
