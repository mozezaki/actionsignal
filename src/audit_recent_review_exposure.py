"""Cross-check prior human decisions against later AI exposure; never assign test rows."""
import hashlib
import json
from collections import Counter
from pathlib import Path
from audit_final_families import audit

ROOT=Path(__file__).resolve().parents[1]


def main():
    out=ROOT/'data/private/recent_review_exposure_20270101'
    if out.exists():raise FileExistsError('Preserve the prior audit snapshot')
    paths={
        'recent_human_review':ROOT/'data/private/final_review_round1.jsonl',
        'original_development':ROOT/'data/private/development36_adjudicated_v1.jsonl',
        'additional_ai_review':ROOT/'data/private/additional_real_ai_review_v1/reviewed.jsonl',
        'dot_ai_review':ROOT/'data/private/dot_email_intake_v1/assistant_review_20270101/reviewed.jsonl'}
    loaded={name:[json.loads(s) for s in p.read_text(encoding='utf-8').splitlines() if s.strip()]
            for name,p in paths.items()}
    recent=loaded['recent_human_review']
    assert len(recent)==38
    seen=[]
    for name,rows in loaded.items():
        if name=='recent_human_review':continue
        for r in rows:
            copied=dict(r)
            copied['id']=name+':'+r['id']
            copied['template_group']=name+':'+str(r.get('template_group') or r.get('family_id') or r['id'])
            seen.append(copied)
    private,summary=audit({'recent_human_review':recent,'historical_development':seen})
    pending=private['pending']
    linked={r['id'] for r in pending if r['linked_to_seen_development']}
    out.mkdir(parents=True)
    (out/'family_suggestions.json').write_text(json.dumps(private,indent=2)+'\n',encoding='utf-8')
    report=dict(stage='automated_recent_review_exposure_crosscheck',final_test=False,
        recent_human_decisions=38,existing_ai_exposed_representations=len(seen),
        human_label_counts=dict(Counter(r['label'] for r in recent)),
        potentially_linked_to_seen_rows=len(linked),
        linked_human_label_counts=dict(Counter(r['label'] for r in recent if r['id'] in linked)),
        unlinked_human_label_counts=dict(Counter(r['label'] for r in recent if r['id'] not in linked)),
        unlinked_is_independent_gold=False,new_test_rows_assigned=0,
        screening_flags=summary['flag_counts'],human_labels_changed=0,
        new_semantic_review=False,reserved_nine_read=False,reserved_sixty_read=False,
        source_sha256={name:hashlib.sha256(p.read_bytes()).hexdigest() for name,p in paths.items()},
        audit_runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        grouping_code_sha256=hashlib.sha256((ROOT/'src/audit_final_families.py').read_bytes()).hexdigest(),
        limitations=['Subject, masked-text and character-similarity links are conservative suggestions, not adjudicated identity.',
            'Later AI exposure must be considered even when human labels were supplied earlier.',
            'Unlinked rows are not cleared for test use, privacy, verified receipt or semantic independence.',
            'This compares36 development,7 additional AI and99 Dot representations; it is not an exhaustive cross-corpus audit.',
            'Original human decisions and source files remain unchanged. No bodies or identifiers are published.'])
    (ROOT/'results/recent_review_exposure_20270101.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
