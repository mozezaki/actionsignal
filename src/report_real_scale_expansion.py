"""Publish an aggregate-only account of real-source and synthetic expansion."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(name):return json.loads((ROOT/'results'/name).read_text(encoding='utf-8'))
def main():
    inv=read('real_scale_provisional_inventory.json');screen=read('real_scale_label_screen.json')
    quality=read('real_scale_annotation_quality.json');families=read('real_scale_family_audit.json')
    enron=read('desktop_enron_completed_review_20270101.json');syn=read('synthetic_extension_600.json')
    focused=read('real_scale_urgency_review.json')
    urgent_checks=read('real_scale_urgent_prediction_review.json')
    counts=inv['labels'];origins=inv['label_origins']
    text=f'''# Real-data expansion and separate synthetic extension

Updated 1 January 2027. This report supersedes the first 60-case desktop review as the current expansion status. It does not replace frozen experiments or certify an independent final test.

![Provisional real message counts and source coverage](../visuals/real_scale_inventory.svg)

## What was completed

| Material | Count | Interpretation |
|---|---:|---|
| New real-source annotation pool | {screen['real_source_rows']:,} | 1,500 NUS SMS and 1,500 Enron emails; historical, enriched selection |
| Provisional real representatives after quality/family filters | {inv['provisional_real_representatives']:,} | AI annotations, private development inventory |
| Model-suggested labels within representatives | {origins.get('local_model_suggestion',0):,} | No claim of individual assistant or human validation |
| Assistant full-text labels within representatives | {origins.get('assistant_full_text_review',0):,} | Identified separately per row |
| Separate Enron shortlist | {enron['total_fully_read']} fully read | {enron['total_provisional_label_rows']} labels, 10 exclusions, one hold; four additional family-screen exclusions |
| Full-text quality sample within the new pool | 120 | 60 SMS and 60 emails; frozen assistant decisions before viewing model predictions |
| Separate targeted full-text review within the new pool | {focused['full_text_rows']} | {focused['labels'].get('urgent',0)} urgent labels; current-immediacy keyword enrichment, not an accuracy sample |
| Additional model-urgent suggestions checked in full | {urgent_checks['full_text_rows']} | {urgent_checks['labels'].get('urgent',0)} retained as urgent; remaining cases corrected or held |
| Frozen synthetic experimental inventory | 2,400 | 1,200 per arm; previous training and scores unchanged |
| Separate synthetic extension | {syn['rows']} | 300 Hebrew, 300 English; 200 per class; 50 authored scenario families |

The 2,000-real-example count target is {'met for provisional real development representatives' if inv['target_count_met'] else 'not yet met after conservative filtering'}. It is **not** a target of 2,000 independently verified labels. New synthetic inventory plus the extension totals 3,000; the historical 210 remain separate. Do not add overlapping collections or count frozen copies again.

Provisional real label counts: **{counts.get('urgent',0)} urgent, {counts.get('non_urgent',0)} non-urgent, {counts.get('unclear',0)} unclear**. There are zero newly human-approved labels, zero new training rows, and zero final-test rows. These are genuine source messages, but their labels and privacy review remain provisional.

## Annotation quality

The local annotator was `{screen['model']}` at revision `{screen['revision']}`, with thinking disabled, greedy decoding, full supplied text and no invented receipt timestamps. The first 1,512 rows used batch size 8; memory pressure on longer emails prompted a 32-row batch-size-2 check, then a continuation at batch size 4. All inference contracts and the exact ordered merge are recorded. The older Qwen3 pilot had schema and semantic failures. Qwen3.5 fixed some cases but still confused confirmations with requests, mixed-language SMS, cancellation holds and urgency. Its output was therefore retained as suggestions, not promoted automatically to gold data.

The full-text assistant sample excludes the 40 pilot cases. On {quality['both_keep_rows']} cases both reviewers kept, labels agreed in {quality['label_matches']} cases ({quality['label_agreement_fraction']:.1%}). Inclusion decisions agreed in {quality['decision_matches']}/120 cases. There were {quality['differing_cases']} cases with a label or inclusion disagreement. These are **two-AI annotation agreement figures, not classifier accuracy or inter-human agreement**. The assistant sample contains only three urgent cases, so it cannot establish urgent-class reliability. All 120 assistant decisions are preserved; they override model suggestions only for those explicitly reviewed cases.

An additional {focused['full_text_rows']}-message targeted review produced {focused['labels'].get('urgent',0)} urgent, {focused['labels'].get('non_urgent',0)} non-urgent and {focused['labels'].get('unclear',0)} unclear labels, with {focused['decisions'].get('exclude',0)} privacy exclusions. It is disjoint from the quality sample and pilot. These decisions also override suggestions only for the explicitly reviewed records. Keyword enrichment and repeated corporate templates mean its urgent proportion is not a prevalence estimate.

A further {urgent_checks['full_text_rows']} model-urgent suggestions outside those two reviews were read in full. Only {urgent_checks['labels'].get('urgent',0)} retained the urgent label; five became unclear, three non-urgent, and one a policy hold. This targeted correction pass is not an accuracy estimate. Across the three explicit review sets, 229 messages have recorded assistant decisions; 213 survive the representative export. All 42 urgent labels in that export have full-text assistant review. The remaining 2,352 labels are local-model suggestions, so the volume milestone must not be presented as a completed high-quality benchmark.

## Deduplication, exposure and privacy

The 3,000-row pool contains {families['exact_numeric_masked_bodies']} numeric-masked unique bodies and {families['similarity_components']} character-similarity components at cosine threshold 0.90. {families['rows_in_repeated_components']} rows belong to repeated components. The provisional inventory keeps one representative per eligible detected component. This is an approximate family screen, not proof of semantic independence.

Automatic comparison with the reserved 60 candidates flagged {families['reserved_linked_component_rows']} rows after component propagation. Those components are excluded from the provisional representative export. Reserved texts were not displayed for semantic review. The private nine remain unread. Source contributor/mailbox and similarity-family grouping must both constrain any future split; the existing reserved collection is not automatically certified as a final test.

All model-processed messages are recorded as development exposure. Full-text assistant reading is tracked separately. Automatic redaction leaves residual identifiers: source bodies, CSV exports, per-message predictions and review decisions remain private. Source release/license attribution still needs verification before redistribution. No real or reserved message was used as synthetic generation input.

The [publisher release and removal-list checks](real_source_provenance_20270101.md) found no listed withdrawn Enron paths in the user's CSV or selected pools. That path-only check does not establish release equivalence or redistribution permission.

## Synthetic method and limitations

The extension uses 50 independently authored bilingual task definitions and six deterministic conditions: immediate action, a 24-hour deadline, a 96-hour deadline, resolved action, missing receipt time, and missing deadline. It contains 600 distinct rendered bodies, not 600 independent scenarios. Both languages and all variants of a family must stay together in any split. Regular wording can make synthetic evaluation easy; this extension is not evidence of natural-language robustness or a new model-performance result.

The extension stays outside the frozen general/targeted arms. It is not a matched-arm experiment. A future training experiment needs an explicit new protocol; old scores cannot be attributed to these 600 candidates.

The [cross-inventory audit](../results/synthetic_extension_overlap_audit.json) found no exact duplicate bodies or character-similarity pairs at 0.90 between the extension and frozen synthetic arms. This is a textual-overlap check, not proof of semantic diversity. Clean-directory regeneration reproduced the extension bytes exactly.

## Reproduction

Public checks and fictional extension, without private messages:

```bash
python -m unittest discover -s tests
python src/build_synthetic_extension_600.py
```

The extension refuses to overwrite an existing output directory. Its renderer reads no real messages. Private-source procedures are `prepare_real_scale_pool.py`, `label_real_scale_pool.py`, `audit_real_scale_labels.py`, `audit_real_scale_families.py`, `record_real_scale_quality_review.py`, and `finalize_real_scale_inventory.py`; each takes explicit private inputs and records provenance. Source files and AI reference annotations are not redistributed, so private annotation results cannot be reproduced from this public repository alone.

Evidence: [selection](../results/real_scale_pool_selection.json), [model screening](../results/real_scale_label_screen.json), [annotation agreement](../results/real_scale_annotation_quality.json), [family audit](../results/real_scale_family_audit.json), [provisional inventory](../results/real_scale_provisional_inventory.json), [completed shortlist](../results/desktop_enron_completed_review_20270101.json), and [synthetic extension](../results/synthetic_extension_600.json).

## Remaining work

- Resolve annotation disagreements and cancellation policy; audit more genuine urgent messages and Hebrew coverage.
- Complete privacy, licensing, receipt-time and source/family audits.
- Obtain independent review where feasible; otherwise disclose AI labels and their measured disagreement.
- Lock a final split and protocol before final scoring. Do not report annotation agreement as model performance.
'''
    (ROOT/'docs/real_scale_expansion_20270101.md').write_text(text,encoding='utf-8')
    print('Wrote aggregate-only expansion report.')
if __name__=='__main__':main()
