"""Post-hoc formatting audit of rejected quotes; never repairs predictions or labels."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE_FIELDS = ('action_evidence', 'deadline_evidence', 'immediate_evidence')
CATEGORIES = ('whitespace_only', 'unicode_or_case_normalization', 'not_matched_after_normalization')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line.strip()]


def collapse_whitespace(value):
    return re.sub(r'\s+', ' ', value).strip()


def folded(value):
    return collapse_whitespace(unicodedata.normalize('NFKC', value).casefold())


def quote_difference(value, sources):
    if value is None:
        return 'strict_match'
    if not isinstance(value, str) or not value.strip():
        return 'not_matched_after_normalization'
    if any(value in source for source in sources):
        return 'strict_match'
    if any(collapse_whitespace(value) in collapse_whitespace(source) for source in sources):
        return 'whitespace_only'
    if any(folded(value) in folded(source) for source in sources):
        return 'unicode_or_case_normalization'
    return 'not_matched_after_normalization'


def classify_rejected_quotes(facts, row):
    sources = [row.get('subject') or '', row['text']]
    fields = {key: quote_difference(facts[key], sources) for key in EVIDENCE_FIELDS}
    rejected = [category for category in fields.values() if category != 'strict_match']
    if not rejected:
        raise ValueError('Expected at least one strict quote rejection')
    category = max(rejected, key=CATEGORIES.index)
    return category, fields


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--predictions', type=Path, required=True)
    parser.add_argument('--references', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        raise FileExistsError('Preserve completed audit')
    plan = json.loads((ROOT/'results/qwen_expanded_agreement_plan.json').read_text(encoding='utf-8'))
    comparison_path = ROOT/'results/qwen_expanded_agreement_results.json'
    comparison = json.loads(comparison_path.read_text(encoding='utf-8'))
    run = next(r for r in comparison['runs'] if r['variant'] == 'qwen3_extract')
    assert digest(args.predictions) == run['prediction_sha256']
    assert digest(args.references) == plan['reference_sha256']
    references = load(args.references)
    predictions = load(args.predictions)
    assert [r['id'] for r in references] == [r['id'] for r in predictions]
    errors = Counter(p['parse_error'] for p in predictions if p['parse_error'])
    assert dict(errors) == run['structural_errors']
    categories = Counter()
    field_counts = {key: Counter() for key in EVIDENCE_FIELDS}
    for row, prediction in zip(references, predictions):
        if prediction['parse_error'] != 'nonliteral_evidence':
            continue
        facts = json.loads(prediction['response'].strip())
        category, fields = classify_rejected_quotes(facts, row)
        categories[category] += 1
        for key, value in fields.items():
            field_counts[key][value] += 1
    result = dict(
        stage='posthoc_rejected_evidence_format_audit', final_test=False,
        independent_human_gold=False, model_rerun=False,
        predictions_modified=False, reference_labels_modified=False,
        parser_modified=False, rescored=False, new_accepted_rows=0,
        reference_rows=len(references), invalid_outputs=run['invalid_outputs'],
        structural_errors=dict(errors), quote_rejection_rows=errors['nonliteral_evidence'],
        row_categories={key: categories[key] for key in CATEGORIES},
        field_categories={key: dict(value) for key, value in field_counts.items()},
        prediction_sha256=digest(args.predictions), reference_sha256=digest(args.references),
        comparison_sha256=digest(comparison_path), runner_sha256=digest(Path(__file__)),
        limitations=[
            'Post-hoc diagnosis after observing the 126 failures; not a preregistered repair experiment.',
            'A normalized string match does not establish semantic correctness or policy validity.',
            'Whitespace and Unicode/case checks preserve subject and body as separate sources.',
            'Not matched is not proof of hallucination: paraphrase, partial quotations or redaction may also explain a mismatch.',
            'The strict parser stops at its first error; a quote-format difference may coexist with later validation failures.',
            'All original 126 invalid outputs remain invalid in the published comparison.',
            'Only aggregate counts are published; source text, quotes and row identifiers remain private.'
        ])
    assert sum(result['row_categories'].values()) == result['quote_rejection_rows']
    args.out.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({key:result[key] for key in ['invalid_outputs','quote_rejection_rows','row_categories','field_categories']}))


if __name__ == '__main__':
    main()
