"""Twelve English drafts from authored fictional briefs; no real-message inputs."""
import json
import time
from pathlib import Path
from generate_hf_pilot import ROOT, validate_response
from generate_final_pilot import sha

BRIEFS={
 'final_general_0001':[
  'Library membership charge failed. Required payment by 6 pm today to retain borrowing access.',
  'Appliance installment payment is required by 8 January at noon, more than48h after receipt.',
  'A refund destination needs clarification. Ask the recipient to contact the accounts desk; give no deadline or immediate cue.'],
 'final_targeted_0001':[
  'Community pottery studio rental fee: recipient must pay by 3 January at noon.',
  'Same pottery studio rental fee and required payment; deadline is instead 8 January at noon.',
  'Same pottery studio rental fee and required payment; no deadline or immediate cue is supplied.'],
 'final_general_0012':[
  'Haircut booking: confirmation is mandatory by 6 pm today to retain the slot.',
  'Passport photo appointment has been confirmed. Recipient need not reply or do anything now.',
  'Vehicle service appointment: coordinator asks recipient to contact the garage to clarify booking details; no deadline or immediate cue.'],
 'final_targeted_0012':[
  'Portrait studio booking: recipient must confirm attendance by 2 pm today to retain the booking.',
  'Same portrait studio booking is already confirmed; an optional lighting-preference form closes at 2 pm today. Skipping it does not affect the booking.',
  'Same portrait studio booking needs clarification; ask recipient to contact the studio. No deadline or immediate cue.']}

SYSTEM='''Write short, natural fictional service notifications in English from the supplied briefs. Address the reader directly as you/your; never say recipient or ask the recipient. These briefs are invented, not real user messages. Preserve each brief's action requirement, optionality and deadline exactly; do not add consequences, dates, urgency cues or extra tasks. Avoid invented personal names, URLs, contact details, authentication codes and account numbers. Use ordinary date/time wording. Never mention hours after receipt or explain the classification. Return one JSON object with a rows array. Each row has exactly id, subject, text, evidence. First compose text, then copy a nonempty consecutive substring from that exact text into evidence, preserving capitalization and punctuation. Do not copy evidence from the brief. Text length40-450 characters. Do not discuss labels, ambiguity, missing context, these instructions or the research. Do not copy a brief verbatim as commentary; write the notification itself. No markdown.'''


def main():
    out=ROOT/'runs/api/briefed_translation_pilot_v2'
    if out.exists():raise FileExistsError(out)
    source=ROOT/'data/generated/final_v1/generation_specs.jsonl'
    specs=[json.loads(s) for s in source.read_text().splitlines() if s.strip()]
    model_id='Qwen/Qwen3-4B-Instruct-2507'
    revision=json.loads((ROOT/'config/final_models.json').read_text())[model_id]['revision']
    import torch
    from transformers import AutoModelForCausalLM,AutoTokenizer,set_seed
    if not torch.cuda.is_available():raise RuntimeError('CUDA required')
    options=dict(max_new_tokens=1500,do_sample=True,temperature=0.5,top_p=0.9,top_k=20)
    out.mkdir(parents=True)
    manifest=dict(model=model_id,revision=revision,options=options,base_seed=20270101,
                  specs_sha256=sha(source.read_bytes()),runner_sha256=sha(Path(__file__).read_bytes()),
                  system=SYSTEM,briefs=BRIEFS,real_message_inputs=False,
                  method='local_English_drafts_then_assistant_Hebrew_adaptation_and_review',
                  accepted_training_rows=0,human_approved=0)
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    tokenizer=AutoTokenizer.from_pretrained(model_id,revision=revision)
    model=AutoModelForCausalLM.from_pretrained(model_id,revision=revision,dtype=torch.bfloat16,device_map='cuda',attn_implementation='sdpa',use_kernels=False)
    model.eval()
    all_candidates=[]
    for index,(group,briefs) in enumerate(BRIEFS.items()):
        original=[r for r in specs if r['scenario_group']==group]
        if [r['requested_label'] for r in original]!=['urgent','non_urgent','unclear']:raise ValueError('Unexpected spec order')
        request=[dict(id=r['id'],received_at=r['received_at'],brief=b) for r,b in zip(original,briefs)]
        messages=[dict(role='system',content=SYSTEM),dict(role='user',content=json.dumps(request))]
        rendered=tokenizer.apply_chat_template(messages,tokenize=False,add_generation_prompt=True,enable_thinking=False)
        inputs=tokenizer(rendered,return_tensors='pt').to('cuda')
        set_seed(20270101+index);start=time.perf_counter()
        with torch.inference_mode():tokens=model.generate(**inputs,**options,pad_token_id=tokenizer.eos_token_id)
        response=tokenizer.decode(tokens[0,inputs['input_ids'].shape[1]:],skip_special_tokens=True)
        (out/f'{group}.raw.json').write_text(json.dumps(dict(messages=messages,response=response,seconds=time.perf_counter()-start,seed=20270101+index),ensure_ascii=False,indent=2),encoding='utf-8')
        try:
            candidates=validate_response(response,[dict(r,language='en') for r in original],revision)
        except (ValueError,KeyError,TypeError) as error:
            (out/f'{group}.rejection.json').write_text(json.dumps({'error':str(error),'accepted':0})+'\n')
            print(group+':rejected; retained raw response for explicit review',flush=True)
            continue
        for c,r in zip(candidates,original):
            c.update(target_language=r['language'],translation_required=r['language']=='he',generator=model_id,
                     generation_method=manifest['method'],generator_seed=20270101+index)
        all_candidates.extend(candidates)
        (out/f'{group}.drafts.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in candidates),encoding='utf-8')
        print(group+':3 structural-only English drafts',flush=True)
    (out/'drafts.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in all_candidates),encoding='utf-8')


if __name__=='__main__':main()
