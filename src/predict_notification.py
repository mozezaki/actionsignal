"""Public CPU baseline demo; trains from frozen synthetic bundles, never private data."""
import argparse
import hashlib
import json
from pathlib import Path
from action_policy import aware
from train_urgency import ROOT, LABELS, load, model_input


def read_notification(path):
    row = json.loads(Path(path).read_text(encoding='utf-8-sig'))
    if not isinstance(row, dict) or set(row) - {'text', 'subject', 'received_at'}:
        raise ValueError('Input must contain only text, optional subject and optional received_at')
    if not isinstance(row.get('text'), str) or not row['text'].strip():
        raise ValueError('A nonempty text string is required')
    if row.get('subject') is not None and not isinstance(row['subject'], str):
        raise ValueError('subject must be a string or null')
    receipt = row.get('received_at')
    if receipt is not None and (not isinstance(receipt, str) or aware(receipt) is None):
        raise ValueError('received_at must be null or an ISO timestamp with timezone')
    return row


def frozen_training(arm):
    folder = ROOT / 'data/synthetic/matched2400_v1'
    path = folder / f'{arm}.jsonl'
    expected = json.loads((ROOT / 'results/synthetic2400_manifest.json').read_text())['arm_sha256'][arm]
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != expected:
        raise ValueError('Synthetic bundle hash differs; regenerate using expand_synthetic_2400.py')
    rows = load(path)
    if len(rows) != 1200 or set(r['label'] for r in rows) != set(LABELS):
        raise ValueError('Expected the frozen 1,200-row synthetic arm')
    if any(r.get('source_type') != 'synthetic' or r.get('training_eligible') is not True for r in rows):
        raise ValueError('Only training-eligible synthetic rows are allowed')
    return rows, digest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--arm', choices=['general', 'targeted', 'both'], default='both')
    args = parser.parse_args()
    row = read_notification(args.input)
    from sklearn import __version__
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    outputs = []
    for arm in ['general', 'targeted'] if args.arm == 'both' else [args.arm]:
        train, digest = frozen_training(arm)
        model = make_pipeline(TfidfVectorizer(analyzer='char', ngram_range=(3,5), min_df=1),
                              LogisticRegression(C=1.0, class_weight='balanced', max_iter=2000, random_state=42))
        model.fit([model_input(r) for r in train], [r['label'] for r in train])
        scores = model.predict_proba([model_input(row)])[0]
        outputs.append(dict(arm=arm, prediction=str(model.classes_[scores.argmax()]),
            class_scores={str(label):float(score) for label,score in zip(model.classes_,scores)},
            training_rows=len(train), train_sha256=digest))
    print(json.dumps(dict(model='character TF-IDF + logistic regression', sklearn_version=__version__,
        predictions=outputs, calibrated_confidence=False, evaluation_score=False,
        limitations=['Illustrative inference, not a new evaluation result.',
                    'Character features do not explicitly calculate deadlines.',
                    'Class scores are not calibrated probabilities of correctness.',
                    'Input text is not echoed or saved by this script.']), indent=2))


if __name__ == '__main__':
    main()
