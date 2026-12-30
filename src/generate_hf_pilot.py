"""Direct local Qwen fallback for the 60-candidate pilot; no automatic human approval."""
import argparse
from collections import defaultdict
import importlib.metadata
import json
import os
from pathlib import Path
import re
import time

from generate_final_pilot import SYSTEM, sha

ROOT = Path(__file__).resolve().parents[1]
PILOT_SYSTEM = SYSTEM + '''
Quality rules: follow the requested domain. Use a concrete everyday event, not abstract information or a description of the classification task. The sender should sound like a real service or person. Never explain that context or a deadline is missing; simply omit the missing detail naturally. An unclear message should involve an unresolved issue or requested action whose urgency cannot be determined. An informational message saying no action is needed is NON-URGENT, never unclear. Subjects and bodies must agree. Use ordinary human-readable dates/times, never ISO timestamps in message text. Do not mention class names. Do not use awkward filler to satisfy length.
These invented style examples are guidance only; do not copy their wording or situations:
Hebrew urgent: התשלום עבור החוג לא עבר. כדי לשמור את המקום, יש להסדיר אותו עד היום בשעה 18:00.
Hebrew non-urgent: קיבלנו את התשלום עבור החוג. הקבלה זמינה באזור האישי, ואין צורך לעשות דבר נוסף.
Hebrew unclear: יש בעיה בחיוב האחרון עבור החוג. נא לפנות אלינו כדי לברר מה נדרש להמשך הטיפול.
English urgent: Your access expires tonight. Please renew it by 6 pm today to avoid an interruption.
English non-urgent: Your renewal is complete. Your access will continue as usual.
English unclear: We need to clarify an issue with your renewal. Please contact the service team.
'''
os.environ.setdefault('HF_HOME', str(ROOT / '.deps' / 'huggingface'))
os.environ.setdefault('TOKENIZERS_PARALLELISM', 'false')


def validate_response(content, specs, revision):
    content = content.strip()
    if content.startswith('```json') and content.endswith('```'):
        content = content[7:-3].strip()
    generated = json.loads(content)['rows']
    if not isinstance(generated, list) or len(generated) != 3:
        raise ValueError('Exactly three rows required')
    by_id = {row['id']: row for row in generated}
    if len(by_id) != 3 or set(by_id) != {row['id'] for row in specs}:
        raise ValueError('Generated IDs do not match requested IDs')
    normalized, candidates = set(), []
    for spec in specs:
        row = by_id[spec['id']]
        if set(row) != {'id', 'subject', 'text', 'evidence'} or not all(isinstance(v, str) for v in row.values()):
            raise ValueError('Invalid fields or field types')
        text, evidence = row['text'], row['evidence']
        raw_evidence = evidence
        if evidence.strip() and evidence not in text:
            matches = list(re.finditer(re.escape(evidence), text, flags=re.IGNORECASE))
            if len(matches) == 1:
                evidence = matches[0].group()
                row = dict(row, evidence=evidence)
        if not 40 <= len(text) <= 450 or not evidence.strip() or evidence not in text:
            raise ValueError('Text length or literal evidence check failed')
        if re.search(r'[\u3400-\u9fff]', text):
            raise ValueError('Unexpected CJK script')
        if spec['language'] == 'he' and not re.search(r'[\u0590-\u05ff]', text):
            raise ValueError('Hebrew script missing')
        if spec['language'] == 'en' and (not re.search('[A-Za-z]', text) or re.search(r'[\u0590-\u05ff]', text)):
            raise ValueError('English script check failed')
        key = ' '.join(text.casefold().split())
        if key in normalized:
            raise ValueError('Duplicate text inside group')
        normalized.add(key)
        candidates.append(dict(spec, **{k: row[k] for k in ['subject', 'text', 'evidence']},
                               label=None, proposed_label=spec['requested_label'],
                               source_type='synthetic', generation_status='generated',
                               annotation_status='proposed', training_eligible=False,
                               qa_status='structural_only', reviewer='', generator_revision=revision,
                               raw_evidence=raw_evidence, evidence_case_normalized=evidence != raw_evidence))
    return candidates


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--specs', type=Path, required=True)
    p.add_argument('--run', type=Path, required=True)
    p.add_argument('--model', default='Qwen/Qwen3-4B-Instruct-2507')
    p.add_argument('--max-groups', type=int, default=20, help='Limit this invocation, never expand beyond the 20 pilot groups')
    p.add_argument('--english-drafts', action='store_true', help='Generate English source drafts; Hebrew-target rows still require translation and review')
    a = p.parse_args()
    if not 1 <= a.max_groups <= 20:
        raise ValueError('Pilot invocation must use 1 to 20 groups')
    groups = defaultdict(list)
    for row in map(json.loads, a.specs.read_text(encoding='utf-8').splitlines()):
        if int(row['scenario_group'].rsplit('_', 1)[1]) in [i * 11 for i in range(10)]:
            groups[row['scenario_group']].append(row)
    if len(groups) != 20 or any(len(rows) != 3 for rows in groups.values()):
        raise ValueError('Expected the fixed 60-row pilot plan')
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, set_seed
    if not torch.cuda.is_available():
        raise RuntimeError('CUDA required')
    model_id = a.model
    revision = json.loads((ROOT / 'config/final_models.json').read_text())[model_id]['revision']
    options = dict(max_new_tokens=1800, do_sample=True, temperature=0.7, top_p=0.9, top_k=20)
    manifest = dict(backend='transformers_local_cuda', model=model_id, revision=revision,
                    spec_sha256=sha(a.specs.read_bytes()), system_prompt_sha256=sha(PILOT_SYSTEM.encode()),
                    runner_sha256=sha(Path(__file__).read_bytes()), options=options, base_seed=20261230,
                    private_inputs_sent=False, stage='60_row_pilot_pending_human_review',
                    english_drafts=a.english_drafts,
                    packages={name: importlib.metadata.version(name) for name in ['torch', 'transformers', 'accelerate']})
    a.run.mkdir(parents=True, exist_ok=True)
    manifest_path = a.run / 'manifest.json'
    if manifest_path.exists():
        if json.loads(manifest_path.read_text()) != manifest:
            raise ValueError('Run settings changed; use a fresh directory')
    else:
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    tokenizer = AutoTokenizer.from_pretrained(model_id, revision=revision)
    loader = AutoModelForCausalLM
    if model_id == 'Qwen/Qwen3.5-4B':
        from transformers import Qwen3_5ForCausalLM
        loader = Qwen3_5ForCausalLM
    model = loader.from_pretrained(model_id, revision=revision, dtype=torch.bfloat16,
                                               device_map='cuda', attn_implementation='sdpa', use_kernels=False)
    model.eval()
    completed_this_call = 0
    for index, (group, specs) in enumerate(sorted(groups.items())):
        output_path = a.run / (group + '.candidates.jsonl')
        if output_path.exists():
            continue
        if completed_this_call >= a.max_groups:
            break
        requested_specs = specs
        if a.english_drafts:
            requested_specs = [dict(row, language='en') for row in specs]
        instruction = ('Create independent different scenarios.' if specs[0]['arm'] == 'general' else
                       'Create a coherent contrastive triple: same underlying situation, changing required action, timing, optionality or missing context to satisfy the three requested labels.')
        language_note = ('כתוב בעברית טבעית ופשוטה כמו הודעת מסרון אמיתית בישראל. התאם את ההודעות לתחום המבוקש. אל תכתוב הסברים על הסיווג.'
                         if requested_specs[0]['language'] == 'he' else 'Write natural everyday English notifications.')
        messages = [{'role': 'system', 'content': PILOT_SYSTEM}, {'role': 'user', 'content': instruction + '\n' + language_note +
                    '\nReturn one JSON object with a rows array. No markdown. Each row has exactly id, subject, text, evidence.\n' + json.dumps(requested_specs)}]
        rendered = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True, enable_thinking=False)
        inputs = tokenizer(rendered, return_tensors='pt').to('cuda')
        set_seed(manifest['base_seed'] + index)
        torch.cuda.reset_peak_memory_stats()
        start = time.perf_counter()
        with torch.inference_mode():
            tokens = model.generate(**inputs, **options, pad_token_id=tokenizer.eos_token_id)
        torch.cuda.synchronize()
        new_tokens = tokens[0, inputs['input_ids'].shape[1]:]
        content = tokenizer.decode(new_tokens, skip_special_tokens=True)
        log = dict(messages=messages, rendered_prompt_sha256=sha(rendered.encode()), response=content,
                   seed=manifest['base_seed'] + index, input_tokens=inputs['input_ids'].shape[1],
                   output_tokens=len(new_tokens), seconds=time.perf_counter() - start,
                   peak_allocated_bytes=torch.cuda.max_memory_allocated())
        attempt = len(list(a.run.glob(group + '.attempt*.json'))) + 1
        log_path = a.run / f'{group}.attempt{attempt}.json'
        log_path.write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding='utf-8')
        candidates = validate_response(content, requested_specs, revision)
        if a.english_drafts:
            for candidate, original in zip(candidates, specs):
                candidate['target_language'] = original['language']
                candidate['translation_required'] = original['language'] == 'he'
        output_path.write_text(''.join(json.dumps(row, ensure_ascii=False) + '\n' for row in candidates), encoding='utf-8')
        completed_this_call += 1
        print(f'{group}: 3 structurally valid candidates; human review required', flush=True)
    print(json.dumps({'candidate_files': len(list(a.run.glob('*.candidates.jsonl'))), 'human_approved': 0}))


if __name__ == '__main__':
    main()
