"""Reproducible, unlabeled NUS intake. Source text stays in ignored data/external."""
import argparse
import collections
import hashlib
import json
import random
import re
import unicodedata
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ACTION = re.compile(r'\b(appointment|cancel(?:led|ed|lation)?|reschedul\w*|deadline|due|overdue|payment|bill|invoice|pay|submit|renew|expiry|expires?|collect|delivery|deliver|meeting|remind\w*|urgent|asap|please|must|need you)\b', re.I)
TIME = re.compile(r'\b(today|tomorrow|tonight|now|asap|immediately|before|by|within|\d+\s*(?:hours?|minutes?|days?))\b', re.I)

def country_allowed(country):
    return (country or '').strip().casefold() not in {'', 'unknown', 'india', 'in'}

def normalized_body_hash(text):
    key = ' '.join(unicodedata.normalize('NFKC', text).casefold().split())
    return hashlib.sha256(key.encode('utf-8')).hexdigest()

def apply_exposure(rows, ledger):
    """Carry prior reading forward by ID and normalized body, without approving data."""
    ids = {r['id'] for r in ledger}
    bodies = {r['body_sha256'] for r in ledger if r.get('body_sha256')}
    for row in rows:
        row['development_exposed'] = row['id'] in ids or normalized_body_hash(row['text']) in bodies
        row['exposure_check_scope'] = 'exact_id_and_normalized_body_only'
    return rows

def normalize(message, revision):
    country = message.findtext('source/userProfile/country', '')
    if not country_allowed(country):
        return None
    text = message.findtext('text', '').strip()
    if not text:
        return None
    profile = message.find('messageProfile')
    timestamp = profile.get('time') if profile is not None else None
    contributor = message.findtext('source/userProfile/userID', 'unknown')
    return dict(id='nus_' + message.get('id'), source_type='public_real_candidate',
        source='kite1988/nus-sms-corpus', source_revision=revision,
        text=text, subject='', source_country=country,
        source_contributor=contributor, source_message_time=timestamp,
        received_at=None, language='en_source_claim', label=None,
        annotation_status='unreviewed', training_eligible=False,
        generation_input_allowed=False, split='unassigned',
        keyword_action_match=bool(ACTION.search(text)),
        keyword_time_match=bool(TIME.search(text)),
        qa_flags=['context_and_scope_review_required', 'receipt_time_unverified'] +
            (['replacement_character'] if '\ufffd' in text else []))

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--source', type=Path, default=Path('data/external/nus_real_audit_v1'))
    p.add_argument('--out', type=Path, default=Path('data/external/nus_real_audit_v1/screen_v1'))
    p.add_argument('--exposure-manifest', type=Path, help='Reviewed-message ledger; explicitly missing paths fail')
    a=p.parse_args()
    if a.out.exists():
        raise FileExistsError('Preserve prior intake; use a fresh output path')
    ledger_path = a.exposure_manifest or a.source/'screen_v1'/'development_exposure.jsonl'
    if a.exposure_manifest and not ledger_path.exists():
        raise FileNotFoundError(ledger_path)
    ledger = [json.loads(s) for s in ledger_path.read_text(encoding='utf-8').splitlines() if s.strip()] if ledger_path.exists() else []
    manifest=json.loads((a.source/'source_manifest.json').read_text(encoding='utf-8'))
    raw=(a.source/'source.zip').read_bytes()
    assert hashlib.sha256(raw).hexdigest()==manifest['sha256']
    with zipfile.ZipFile(a.source/'source.zip') as z:
        names=[n for n in z.namelist() if n.endswith('.xml')]
        assert len(names)==1
        root=ET.fromstring(z.read(names[0]))
    candidates=[]; seen=set(); duplicates=0; excluded=0
    for message in root.findall('message'):
        row=normalize(message, manifest['revision'])
        if row is None:
            excluded+=1
            continue
        key=' '.join(unicodedata.normalize('NFKC',row['text']).casefold().split())
        if key in seen:
            duplicates+=1
            continue
        seen.add(key); candidates.append(row)
    pools={'action_and_time':[], 'action_only':[], 'other':[]}
    for r in candidates:
        bucket=('action_and_time' if r['keyword_time_match'] else 'action_only') if r['keyword_action_match'] else 'other'
        pools[bucket].append(r)
    rng=random.Random(42); selected=[]; per_contributor=collections.Counter()
    for bucket, target in [('action_and_time',300),('action_only',150),('other',50)]:
        pool=sorted(pools[bucket],key=lambda r:r['id']); rng.shuffle(pool)
        taken=0
        for r in pool:
            if taken==target: break
            if per_contributor[r['source_contributor']]>=20: continue
            selected.append(dict(r, sampling_stratum=bucket))
            per_contributor[r['source_contributor']]+=1; taken+=1
    apply_exposure(selected, ledger)
    a.out.mkdir(parents=True)
    (a.out/'screening_candidates.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in selected),encoding='utf-8')
    summary=dict(source_manifest=manifest, source_rows=len(root.findall('message')),
        country_or_empty_excluded=excluded, exact_duplicates_removed=duplicates,
        unique_eligible_pool=len(candidates), keyword_pool_counts={k:len(v) for k,v in pools.items()},
        sampled_rows=len(selected), sampled_strata=dict(collections.Counter(r['sampling_stratum'] for r in selected)),
        sampled_country_counts=dict(collections.Counter(r['source_country'] for r in selected)),
        sampled_contributors=len(per_contributor), max_rows_per_contributor=max(per_contributor.values(),default=0),
        seed=42, approved_urgency_labels=0, accepted_training_rows=0,
        exposure_ledger_rows=len(ledger),
        exposure_manifest_sha256=hashlib.sha256(ledger_path.read_bytes()).hexdigest() if ledger_path.exists() else None,
        sampled_development_exposed=sum(r['development_exposed'] for r in selected),
        runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        limitations=['Keyword matches are retrieval flags, never urgency labels.',
          'Contributor cap is a sampling control, not a verified thread or template split.',
          'Exposure checks match exact IDs and normalized bodies only; unflagged does not prove independence.',
          'Country is contributor metadata, not verified origin of every message.',
          'India and unknown country excluded; raw snapshot retained unchanged.',
          'Message timestamp is preserved separately and never asserted to be receipt time.',
          'Sample is enriched, not representative of natural class prevalence.',
          'Published corpus may have appeared in model pretraining.',
          'No source text may be used for synthetic generation.'])
    (a.out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(summary,indent=2))

if __name__=='__main__': main()
