"""Three-class baseline. Accepts explicitly reviewed JSONL; never auto-splits data."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '.deps'))
LABELS = ['urgent', 'non_urgent', 'unclear']

def load(path):
    return [json.loads(s) for s in Path(path).read_text(encoding='utf-8-sig').splitlines() if s.strip()]

def validate(train, evaluation, allow_ai_reviewed_synthetic=False):
    seen_ids, seen_texts, seen_groups = set(), set(), set()
    for name, rows in [('train', train), ('evaluation', evaluation)]:
        if not rows:
            raise ValueError(f'{name} is empty')
        ids, texts, groups = set(), set(), set()
        for r in rows:
            for key in ('id', 'text', 'template_group', 'source_type', 'reviewer'):
                if not isinstance(r.get(key), str) or not r[key].strip():
                    raise ValueError(f'{name}: missing {key}')
            ai_pilot = (name == 'train' and allow_ai_reviewed_synthetic and
                        r.get('source_type') == 'synthetic' and r.get('annotation_status') == 'ai_reviewed'
                        and r.get('reviewer_type') == 'ai' and r.get('human_approved') is False
                        and r.get('training_eligible') is True)
            if r.get('label') not in LABELS or (r.get('annotation_status') != 'approved' and not ai_pilot):
                raise ValueError('Every row needs an approved three-class label')
            text = ' '.join(r['text'].lower().split())
            if r['id'] in ids or text in texts:
                raise ValueError(f'Duplicate row in {name}')
            ids.add(r['id']); texts.add(text); groups.add(r['template_group'])
        if ids & seen_ids or texts & seen_texts or groups & seen_groups:
            raise ValueError('Train/evaluation overlap in IDs, text or template families')
        seen_ids |= ids; seen_texts |= texts; seen_groups |= groups
        if set(r['label'] for r in rows) != set(LABELS):
            raise ValueError(f'{name} must cover all three classes for this pilot comparison')

def model_input(row):
    return f"Received: {row.get('received_at') or 'unknown'}\nSubject: {row.get('subject') or ''}\nMessage: {row['text']}"

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--train', required=True, type=Path)
    p.add_argument('--eval', required=True, type=Path)
    p.add_argument('--out', required=True, type=Path)
    p.add_argument('--seed', type=int, default=42)
    p.add_argument('--allow-ai-reviewed-synthetic', action='store_true', help='Explicit exploratory mode; never applies to real evaluation labels')
    args = p.parse_args()
    if args.out.exists():
        raise FileExistsError('Preserve prior results; choose a fresh output path')
    train, evaluation = load(args.train), load(args.eval)
    validate(train, evaluation, args.allow_ai_reviewed_synthetic)
    from sklearn import __version__
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
    model = make_pipeline(TfidfVectorizer(analyzer='char', ngram_range=(3,5), min_df=1),
                          LogisticRegression(C=1.0, class_weight='balanced', max_iter=2000, random_state=args.seed))
    model.fit([model_input(r) for r in train], [r['label'] for r in train])
    pred = model.predict([model_input(r) for r in evaluation]).tolist()
    gold = [r['label'] for r in evaluation]
    report = {
        'model': 'character TF-IDF (3-5) + balanced logistic regression C=1',
        'seed': args.seed, 'sklearn_version': __version__, 'n_train': len(train), 'n_eval': len(evaluation),
        'exploratory_ai_reviewed_training': args.allow_ai_reviewed_synthetic,
        'train_sha256': hashlib.sha256(args.train.read_bytes()).hexdigest(),
        'eval_sha256': hashlib.sha256(args.eval.read_bytes()).hexdigest(),
        'runner_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'accuracy': accuracy_score(gold,pred),
        'metrics': classification_report(gold,pred,labels=LABELS,output_dict=True,zero_division=0),
        'label_order': LABELS, 'confusion_matrix': confusion_matrix(gold,pred,labels=LABELS).tolist(),
        'predictions': [{'id':r['id'],'gold':r['label'],'prediction':v} for r,v in zip(evaluation,pred)],
        'limitations': ['Character model does not explicitly calculate date intervals.', 'Template groups require prior manual near-duplicate review.', 'Performance applies only to the supplied evaluation set.']
    }
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:report[k] for k in ('n_train','n_eval','accuracy','metrics')},indent=2))

if __name__ == '__main__':
    main()
