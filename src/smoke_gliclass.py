"""One optimizer update on authored fixtures. Not a research training run or evaluation."""
import argparse
import hashlib
import importlib.metadata
import json
import os
import platform
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('HF_HOME', str(ROOT / '.deps' / 'huggingface'))
os.environ.setdefault('TOKENIZERS_PARALLELISM', 'false')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        raise FileExistsError(args.out)
    import torch
    from transformers import AutoTokenizer, set_seed
    from gliclass import GLiClassModel
    from gliclass.data_processing import GLiClassDataset, DataCollatorWithPadding, AugmentationConfig

    if not torch.cuda.is_available():
        raise RuntimeError('CUDA is required for this hardware smoke test')
    set_seed(42)
    torch.backends.cuda.enable_cudnn_sdp(False)
    model_id = 'knowledgator/gliclass-multilang-mini'
    revision = json.loads((ROOT / 'config/final_models.json').read_text())[model_id]['revision']
    tokenizer = AutoTokenizer.from_pretrained(model_id, revision=revision)
    model = GLiClassModel.from_pretrained(model_id, revision=revision).to('cuda')
    model.config.problem_type = 'single_label_classification'
    labels = ['urgent', 'non_urgent', 'unclear']
    # GLiClass 0.1.22 initializes this to -1; exclusive classification needs a fixed count.
    model.model.num_labels = len(labels)
    fixtures = [
        ('Please confirm the required booking within two hours.', 'urgent'),
        ('Your payment was received. No action is needed.', 'non_urgent'),
        ('Please contact us about your account.', 'unclear'),
        ('נדרש אישור הגעה תוך שעתיים.', 'urgent'),
        ('התשלום התקבל. אין צורך בפעולה נוספת.', 'non_urgent'),
        ('נא ליצור קשר בנוגע לחשבון.', 'unclear'),
    ]
    examples = [{'text': text, 'all_labels': list(labels), 'true_labels': [label]} for text, label in fixtures]
    dataset = GLiClassDataset(examples, tokenizer, AugmentationConfig(enabled=False),
                             max_length=192, problem_type='single_label_classification',
                             architecture_type=model.config.architecture_type,
                             prompt_first=model.config.prompt_first, shuffle_labels=False)
    collator = DataCollatorWithPadding(device='cuda')
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-5)
    # Small parameters suffice to verify the optimizer changed weights without a full model copy.
    tracked = {name: p.detach().clone() for name, p in model.named_parameters()
               if p.requires_grad and p.numel() <= 1024}
    torch.cuda.reset_peak_memory_stats()
    started = time.perf_counter()
    model.train()
    optimizer.zero_grad(set_to_none=True)
    losses = []
    for i in range(len(dataset)):
        batch = collator([dataset[i]])
        batch = {key: value.to('cuda') if isinstance(value, torch.Tensor) else value
                 for key, value in batch.items()}
        if int(batch['labels'].item()) != labels.index(fixtures[i][1]):
            raise RuntimeError('Dataset label order does not match the fixed class order')
        with torch.autocast('cuda', dtype=torch.bfloat16):
            output = model(**batch)
            if tuple(output.logits.shape) != (1, 3):
                raise RuntimeError(f'Unexpected classification shape: {tuple(output.logits.shape)}')
            loss = output.loss.mean()
        if not torch.isfinite(loss):
            raise RuntimeError('Nonfinite fixture loss')
        (loss / len(dataset)).backward()
        losses.append(float(loss.detach()))
    norm = torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0, error_if_nonfinite=True)
    optimizer.step()
    torch.cuda.synchronize()
    changed = [name for name, p in model.named_parameters()
               if name in tracked and not torch.equal(p.detach(), tracked[name])]
    if not changed:
        raise RuntimeError('No tracked model weight changed')
    report = {
        'purpose': 'engineering_smoke_only_not_research_evidence',
        'model': model_id, 'revision': revision, 'fixture_rows': len(fixtures),
        'optimizer_steps': 1, 'gradient_accumulation': len(fixtures), 'seed': 42,
        'losses': losses, 'gradient_norm_before_clip': float(norm),
        'changed_small_parameter_tensors': len(changed),
        'trainable_parameters': sum(p.numel() for p in model.parameters() if p.requires_grad),
        'elapsed_seconds': time.perf_counter() - started,
        'peak_allocated_bytes': torch.cuda.max_memory_allocated(),
        'gpu': torch.cuda.get_device_name(), 'cuda': torch.version.cuda,
        'python': platform.python_version(),
        'packages': {name: importlib.metadata.version(name) for name in ['torch', 'transformers', 'gliclass']},
        'real_data_used': False, 'checkpoint_saved': False,
        'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'fixture_sha256': hashlib.sha256(json.dumps(fixtures, ensure_ascii=False).encode()).hexdigest(),
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open('x', encoding='utf-8') as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
