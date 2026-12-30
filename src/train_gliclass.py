"""Exploratory full-weight training on approved data and development evaluation only."""
import argparse
import gc
import hashlib
import importlib.metadata
import json
import math
import os
from pathlib import Path
import random
import time

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('HF_HOME', str(ROOT / '.deps' / 'huggingface'))
os.environ.setdefault('TOKENIZERS_PARALLELISM', 'false')
LABELS = ['urgent', 'non_urgent', 'unclear']
DESCRIPTIONS = ['urgent: required action within 48 hours or immediately',
                'non-urgent: optional, resolved, no action needed, or clearly later than 48 hours',
                'unclear: required action or timing cannot be determined']


def load_checked(train_path, dev_path, allow_ai_reviewed_synthetic=False):
    sets = []
    for name, path in [('train', train_path), ('development', dev_path)]:
        rows = [json.loads(s) for s in path.read_text(encoding='utf-8-sig').splitlines() if s.strip()]
        if not rows or set(r.get('label') for r in rows) != set(LABELS):
            raise ValueError(f'{name} must contain all three approved classes')
        for row in rows:
            ai_training = (name == 'train' and allow_ai_reviewed_synthetic and
                           row.get('annotation_status') == 'ai_reviewed' and
                           row.get('source_type') == 'synthetic' and row.get('reviewer_type') == 'ai' and
                           row.get('human_approved') is False and row.get('training_eligible') is True)
            if (row.get('annotation_status') != 'approved' and not ai_training) or not row.get('reviewer'):
                raise ValueError('Approved data required; AI-reviewed synthetic training needs explicit opt-in')
            if not all(isinstance(row.get(k), str) and row[k].strip() for k in ['id', 'text', 'template_group']):
                raise ValueError('Missing ID, text or family')
            if 'test' in str(row.get('split', '')).lower() or 'holdout' in str(row.get('split', '')).lower():
                raise ValueError('This exploratory runner never accepts test/holdout rows')
        ids = {r['id'] for r in rows}
        texts = {' '.join(r['text'].casefold().split()) for r in rows}
        if len(ids) != len(rows) or len(texts) != len(rows):
            raise ValueError('Within-file duplicate IDs/text')
        sets.append((rows, ids, texts, {r['template_group'] for r in rows}))
    if any(sets[0][i] & sets[1][i] for i in [1, 2, 3]):
        raise ValueError('Training/development overlap in IDs, exact text or families')
    return sets[0][0], sets[1][0]


def model_input(row):
    return f"Received: {row.get('received_at') or 'unknown'}\nSubject: {row.get('subject') or ''}\nMessage: {row['text']}"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--train', type=Path, required=True)
    p.add_argument('--dev', type=Path, required=True)
    p.add_argument('--run', type=Path, required=True)
    p.add_argument('--epochs', type=int, default=5)
    p.add_argument('--max-updates', type=int, default=None, help='Optional fixed optimizer-update cap; never selected using dev scores')
    p.add_argument('--seed', type=int, default=42)
    p.add_argument('--allow-ai-reviewed-synthetic', action='store_true', help='Explicit training-only allowance; never accepts AI evaluation gold')
    a = p.parse_args()
    if a.epochs < 1 or a.run.exists():
        raise ValueError('Positive epoch count and fresh run directory required')
    if a.max_updates is not None and a.max_updates < 1:
        raise ValueError('Positive update cap required')
    train, dev = load_checked(a.train, a.dev, a.allow_ai_reviewed_synthetic)
    import torch
    from transformers import AutoTokenizer, set_seed
    from gliclass import GLiClassModel
    from gliclass.data_processing import GLiClassDataset, DataCollatorWithPadding, AugmentationConfig
    from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
    if not torch.cuda.is_available():
        raise RuntimeError('CUDA required')
    set_seed(a.seed)
    torch.backends.cuda.enable_cudnn_sdp(False)
    model_id = 'knowledgator/gliclass-multilang-mini'
    revision = json.loads((ROOT / 'config/final_models.json').read_text())[model_id]['revision']
    tokenizer = AutoTokenizer.from_pretrained(model_id, revision=revision)
    model = GLiClassModel.from_pretrained(model_id, revision=revision, use_kernels=False).to(device='cuda', dtype=torch.float32)
    model.config.problem_type = 'single_label_classification'
    model.model.num_labels = 3
    def dataset(rows):
        records = [dict(text=model_input(r), all_labels=list(DESCRIPTIONS), true_labels=[DESCRIPTIONS[LABELS.index(r['label'])]]) for r in rows]
        return GLiClassDataset(records, tokenizer, AugmentationConfig(enabled=False), max_length=384,
                               problem_type='single_label_classification', architecture_type=model.config.architecture_type,
                               prompt_first=model.config.prompt_first, shuffle_labels=False)
    train_ds, dev_ds = dataset(train), dataset(dev)
    collator = DataCollatorWithPadding(device='cuda')
    def batch(ds, i):
        return {k: v.to('cuda') if isinstance(v, torch.Tensor) else v for k, v in collator([ds[i]]).items()}
    def evaluate(current_model, phase):
        current_model.eval()
        predictions = []
        with torch.inference_mode():
            for i, row in enumerate(dev):
                with torch.autocast('cuda', dtype=torch.bfloat16):
                    logits = current_model(**batch(dev_ds, i)).logits.float()
                if logits.shape != (1, 3) or not torch.isfinite(logits).all():
                    raise RuntimeError('Invalid evaluation logits')
                probabilities = logits.softmax(-1)[0].cpu().tolist()
                predictions.append(dict(id=row['id'], true_label=row['label'], predicted_label=LABELS[max(range(3), key=lambda j: probabilities[j])], probabilities=probabilities))
        truth = [r['true_label'] for r in predictions]; pred = [r['predicted_label'] for r in predictions]
        result = dict(accuracy=accuracy_score(truth, pred), macro_f1=f1_score(truth, pred, labels=LABELS, average='macro', zero_division=0),
                      per_class=classification_report(truth, pred, labels=LABELS, output_dict=True, zero_division=0),
                      confusion_matrix=confusion_matrix(truth, pred, labels=LABELS).tolist())
        (a.run / f'{phase}_predictions.jsonl').write_text(''.join(json.dumps(r) + '\n' for r in predictions))
        return result
    a.run.mkdir(parents=True)
    manifest = dict(stage='legacy_development_exploratory_not_final_test', model=model_id, revision=revision,
                    allow_ai_reviewed_synthetic=a.allow_ai_reviewed_synthetic,
                    seed=a.seed, epochs=a.epochs, learning_rate=1e-5, weight_decay=0.01, micro_batch=1,
                    accumulation_steps=5, max_length=384, checkpoint_selection='fixed_update_cap' if a.max_updates else 'last_epoch_fixed_in_advance',
                    max_updates=a.max_updates,
                    label_order=LABELS, label_descriptions=DESCRIPTIONS, train_rows=len(train), dev_rows=len(dev),
                    train_sha256=hashlib.sha256(a.train.read_bytes()).hexdigest(), dev_sha256=hashlib.sha256(a.dev.read_bytes()).hexdigest(),
                    script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                    precision='float32 weights/AdamW state; bfloat16 autocast',
                    gpu=torch.cuda.get_device_name(), packages={n:importlib.metadata.version(n) for n in ['torch','gliclass','transformers','scikit-learn']},
                    dev_text_inputs_over_384_tokens=sum(len(tokenizer(model_input(r))['input_ids']) > 384 for r in dev),
                    deterministic_algorithms=False, limitations=['Small historical training set; development results only.', 'Input truncation may remove relevant context. No model or prompt selection on a locked test.'])
    (a.run / 'manifest.json').write_text(json.dumps(manifest, indent=2))
    before = evaluate(model, 'pretrained')
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-5, weight_decay=0.01)
    torch.cuda.reset_peak_memory_stats(); started = time.perf_counter(); epoch_losses = []
    updates = 0; examples_seen = 0; distinct_seen = set()
    for epoch in range(a.epochs):
        model.train(); order = list(range(len(train))); random.shuffle(order); losses=[]
        for start in range(0, len(order), 5):
            chunk = order[start:start+5]; optimizer.zero_grad(set_to_none=True)
            for i in chunk:
                with torch.autocast('cuda', dtype=torch.bfloat16):
                    loss = model(**batch(train_ds, i)).loss.mean()
                if not torch.isfinite(loss): raise RuntimeError('Nonfinite training loss')
                (loss / len(chunk)).backward(); losses.append(float(loss.detach()))
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0, error_if_nonfinite=True); optimizer.step()
            updates += 1; examples_seen += len(chunk); distinct_seen.update(chunk)
            if a.max_updates is not None and updates >= a.max_updates: break
        epoch_losses.append(sum(losses)/len(losses))
        print(json.dumps({'epoch':epoch+1,'mean_train_loss':epoch_losses[-1]}), flush=True)
        if a.max_updates is not None and updates >= a.max_updates: break
    torch.cuda.synchronize(); seconds=time.perf_counter()-started
    peak=torch.cuda.max_memory_allocated(); after=evaluate(model,'finetuned')
    model.eval()
    with torch.inference_mode(): probe=model(**batch(train_ds,0)).logits.float().cpu()
    model.save_pretrained(a.run/'checkpoint'); tokenizer.save_pretrained(a.run/'checkpoint')
    del optimizer, model; gc.collect(); torch.cuda.empty_cache()
    restored=GLiClassModel.from_pretrained(a.run/'checkpoint',use_kernels=False).to(device='cuda',dtype=torch.float32)
    restored.config.problem_type='single_label_classification';restored.model.num_labels=3;restored.eval()
    with torch.inference_mode(): reloaded=restored(**batch(train_ds,0)).logits.float().cpu()
    if not torch.allclose(probe,reloaded,rtol=1e-4,atol=1e-4):raise RuntimeError('Saved checkpoint reload mismatch')
    report=dict(pretrained=before,finetuned=after,epoch_losses=epoch_losses,training_seconds=seconds,
                peak_allocated_bytes=peak,optimizer_steps=updates,training_examples_seen=examples_seen,
                distinct_training_rows_seen=len(distinct_seen),checkpoint_reload_verified=True,
                final_test=False)
    (a.run/'metrics.json').write_text(json.dumps(report,indent=2))
    print(json.dumps({'pretrained_macro_f1':before['macro_f1'],'finetuned_macro_f1':after['macro_f1'],'checkpoint_reload_verified':True}))


if __name__ == '__main__': main()
