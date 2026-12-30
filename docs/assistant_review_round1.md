# Delegated assistant review,30December2026

Daniel explicitly asked the assistant to review the two pending batches. This
replaces the requirement to wait for his pilot CSV before proceeding with
synthetic expansion. It does not turn AI decisions into human annotations.

## Synthetic pilot:60 reviewed and accepted after revision

All60 original messages were read in full, including subject, body, receipt time,
language and group context. Review was non-blind: the assistant authored the
pilot and could see proposed labels. Agreement with those labels is therefore
self-review consistency, not independent annotation accuracy.

- 58 messages accepted without changes;2 wording revisions;0 exclusions.
- General arm:30/30 unchanged. Targeted arm:28/30 unchanged,2 revised.
- All60 label assignments retained:20 urgent,20 non-urgent,20 unclear.
- Each arm has30 messages,10 per class,15 Hebrew and15 English.
- No exact duplicate message bodies after revision.
- Human approvals:0. Reviewer type:AI. Training eligibility:synthetic only.

The final targeted group switched from a required safety session to an optional
team discussion. Its two alternate variants now also refer to a safety session,
so the comparison changes attendance requirements/context without changing the
event type. The original artifact is retained; corrections are stored separately.

Urgency-word decoys remain deliberately tagged by their review notes. They are
robustness examples, not evidence that ordinary real notifications commonly use
such contradictory subject wording. The10 targeted families remain together;
their sibling messages must never cross training/evaluation partitions.

The two unchanged-label fractions (100% general,93.3% targeted) exceed the old
operational90% threshold, but they are now assistant self-review statistics.
They must not be presented as a passed human quality gate.

## Real intake:7 provisional AI labels

The seven real notices received3 non-urgent and4 unclear labels; none had an
unambiguous required-action deadline within48h under the current policy.
Conditional action branches with an unknown applicable state were retained as
unclear rather than forced into urgent to fill a quota.

Two messages contained leftover security markers/tracking identifiers. These
were redacted in a new private reviewed copy, and excessive blank lines were
collapsed. Required-action clauses and receipt timestamps were preserved.
Programmatic checks confirmed that the identified markers no longer occur.
Original files and the earlier human-reviewed38-message batch were not changed.

The seven rows remain unassigned, ineligible for training and prohibited as
generation inputs. They are not human gold or an independent evaluation set.
The assistant inspected them solely for annotation/privacy review; their text
was not supplied to any synthetic generation tool. Same-template notices remain
one family even when their dates differ.

## Artifacts and provenance

- Original pilot: data/synthetic/final_assistant_pilot_v1/candidates.jsonl.
- Explicit assistant decisions: assistant_review_decisions.json alongside it.
- Reviewed training messages and equal-size arms: data/synthetic/final_assistant_reviewed_v1/.
- Private real output: data/private/additional_real_ai_review_v1/.
- Public real aggregate: results/additional_real_ai_review_summary.json.
- Every output records its source hash, reviewer type, review note and first-pass
 decision. Neither importer sets human_approved or independent_human_gold true.

The interactive authoring/review model revision and generation seed are not
exposed. Preserve exact text and source hashes; do not claim seed-replayable
generation. The training/evaluation runs remain reproducible from saved inputs
and pinned model revisions, subject to the documented private-data restriction.

The GLiClass loader now supports explicit --allow-ai-reviewed-synthetic for
training only. Its default still rejects such data. AI-reviewed real data and
AI-reviewed evaluation labels remain rejected, even with the flag enabled.

## Expansion decisions

The60 accepted messages count toward the2,400 new-message training target,
separately from the210 historical synthetic examples. There are2,340 remaining
to reach the target. Expansion is no longer blocked on the two user CSVs.

The next batches must broaden receipt times, deadline distances (including the
48-hour boundary), immediate requests, realistic missing context, length and
wording. Avoid inflating counts by changing dates/names alone. In particular,
the pilot's unclear class repeatedly uses contact-without-deadline phrasing;
larger batches must not make that phrase a shortcut for the class.

Use only synthetic scenario specifications for generation, never real intake or
reserved test text. Apply equal generation/review budgets to the two arms and
preserve failures, revisions and family counts. AI screening supports training
data curation; final real-world claims still need honestly described human
labels and sample limitations.
