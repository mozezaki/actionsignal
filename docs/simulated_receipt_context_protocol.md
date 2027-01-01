# Simulated receipt context: separate from real-data evidence

Daniel proposed assigning dates to messages whose receipt times are missing. Original `received_at` fields must remain unknown. An invented date is a hypothetical scenario input, not recovered metadata.

## Existing real inventory

Messages with missing timestamps are not discarded for that reason alone. They remain genuine source messages, with `unclear` when the missing timing prevents a reliable urgent/non-urgent decision. Other reasons for unclear labels include missing action details, unknown conditional status and conflicting instructions. Keep these reasons distinct.

## Optional controlled experiment

Use only already exposed development messages after privacy review, never the reserved nine or sixty candidates. Keep message wording unchanged. For each suitable explicit deadline, record a separate `scenario_received_at`, `scenario_timezone`, `scenario_deadline_at`, `scenario_expected_label`, `scenario_assumptions`, `parent_id` and `context_origin=simulated`. Never populate the original `received_at` or claim `receipt_time_verified=true`.

Choose interpretable paired contexts rather than arbitrary random dates: more than 48 hours before the deadline, within 48 hours before the deadline, and missing receipt context. Do not use an expired deadline unless the message establishes what action remains possible afterward. Do not resolve another missing condition merely by supplying a date. If the deadline has no year or timezone, explicitly mark the assumed year/timezone and the resulting label as conditional on that assumption.

Count each source message once in the real inventory. Additional conditions are **real text with simulated context**, not additional real notifications or natural test cases. All variants, translations and parent messages must remain in the same source/family split. Keep this diagnostic separate from frozen model-comparison results and do not tune on it and subsequently describe it as independent evaluation.

This metadata intervention is not permission to feed real messages into a generative model. No source body may become a synthetic-message generation prompt. Any hypothetical-context diagnostic remains private and outside training/final evaluation until its explicit protocol is frozen.

## Reporting

For a future training experiment, compare a fixed baseline training set against that same set plus the disclosed simulated-context variants. Freeze the variant-building rules, model configuration, training budget and split before scoring. Evaluate on separately held-out genuine real messages from all three classes; artificial timestamp variants are not natural test examples. Report source-parent counts as well as rendered variant counts, and separate any compute-budget confound. This experiment is proposed, not yet executed.

Compare no-context and supplied-context predictions on the same parent messages. Report per-condition support, paired prediction changes, invalid outputs, assumptions and unresolved ambiguity. The question is whether a model uses supplied timing consistently, not whether fabricated timestamps recover historical urgency. Existing fully fictional temporal diagnostics remain separate.

Status: protocol documented; no simulated dates have been written into the real dataset and no results claimed.
