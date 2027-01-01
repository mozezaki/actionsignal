"""Audit reserved contributor overlap using full-source metadata, without displaying bodies."""
import hashlib
import json
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def audit_groups(source_groups, exposure_ids, reserved):
    missing = sorted(set(exposure_ids) - source_groups.keys())
    exposed = set().union(*(source_groups[i] for i in exposure_ids if i in source_groups))
    affected = [r['id'] for r in reserved if r['source_contributor'] in exposed]
    return dict(unmapped_exposure_ids=missing, exposed_contributors=len(exposed),
                reserved_rows=len(reserved), affected_reserved_ids=affected,
                group_audit_passed=not missing and not affected)


def main():
    source = ROOT / 'data/external/nus_real_audit_v1/source.zip'
    manifest = ROOT / 'data/external/nus_real_audit_v1/source_manifest.json'
    ledger = ROOT / 'data/external/nus_real_audit_v1/screen_v1/development_exposure.jsonl'
    reserved_path = ROOT / 'data/private/fresh_public_review_v1/source_records.jsonl'
    raw = source.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == json.loads(manifest.read_text())['sha256']
    with zipfile.ZipFile(source) as z:
        names = [n for n in z.namelist() if n.endswith('.xml')]
        assert len(names) == 1
        root = ET.fromstring(z.read(names[0]))
    # Read metadata only; no message text is accessed, logged, or displayed here.
    groups = defaultdict(set)
    source_id_counts = defaultdict(int)
    for m in root.findall('message'):
        key = 'nus_' + m.get('id')
        groups[key].add(m.findtext('source/userProfile/userID', 'unknown'))
        source_id_counts[key] += 1
    exposures = [json.loads(s)['id'] for s in ledger.read_text().splitlines() if s.strip()]
    records = [json.loads(s) for s in reserved_path.read_text(encoding='utf-8').splitlines() if s.strip()]
    reserved = [dict(id=r['id'], source_contributor=r['source_contributor'])
                for r in records if r['id'].startswith('nus_')]
    detail = audit_groups(groups, exposures, reserved)
    detail.update(audit_date='2027-01-01', disposition='Keep original reservation immutable; affected rows cannot be called contributor-independent of development.',
                  semantic_exposure_added=False, source_bodies_displayed=False)
    (reserved_path.parent / 'nus_group_audit_20270101.json').write_text(json.dumps(detail, indent=2)+'\n')
    report = {k:v for k,v in detail.items() if k not in ('affected_reserved_ids','unmapped_exposure_ids')}
    report.update(affected_reserved_rows=len(detail['affected_reserved_ids']),
                  duplicate_source_id_values=sum(v > 1 for v in source_id_counts.values()),
                  exposure_ids_with_multiple_contributors=sum(len(groups[i]) > 1 for i in set(exposures)),
                  mapping_policy='Conservative union of all contributors for repeated source IDs; IDs alone are not unique in this XML.',
                  unmapped_exposure_count=len(detail['unmapped_exposure_ids']),
                  input_sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in (source, ledger, reserved_path)},
                  limitation='This checks contributor overlap, not semantic independence or pretraining exposure. No labels or final split are assigned.')
    (ROOT / 'results/reserved_nus_group_audit.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
