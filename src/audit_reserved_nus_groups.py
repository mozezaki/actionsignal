"""Audit reserved contributor overlap; disambiguate IDs by hashes without displaying bodies."""
import hashlib
import json
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict
from audit_nus_real import normalized_body_hash
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def audit_groups(source_groups, exposure_ids, reserved):
    missing = sorted(set(exposure_ids) - source_groups.keys())
    exposed = set().union(*(source_groups[i] for i in exposure_ids if i in source_groups))
    affected = [r['id'] for r in reserved if r['source_contributor'] in exposed]
    return dict(unmapped_exposure_ids=missing, exposed_contributors=len(exposed),
                reserved_rows=len(reserved), affected_reserved_ids=affected,
                group_audit_passed=not missing and not affected)


def resolve_exposures(index, ledger):
    matches = [index.get((r['id'], r.get('body_sha256')), set()) for r in ledger]
    return dict(groups=set().union(*matches), unmatched=sum(not m for m in matches),
                ambiguous=sum(len(m) > 1 for m in matches))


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
    # Automatic normalized body hashing resolves repeated IDs; no bodies are displayed.
    groups = defaultdict(set)
    exact_index = defaultdict(set)
    source_id_counts = defaultdict(int)
    for m in root.findall('message'):
        key = 'nus_' + m.get('id')
        groups[key].add(m.findtext('source/userProfile/userID', 'unknown'))
        exact_index[(key, normalized_body_hash(m.findtext('text', '').strip()))].add(
            m.findtext('source/userProfile/userID', 'unknown'))
        source_id_counts[key] += 1
    ledger_rows = [json.loads(s) for s in ledger.read_text().splitlines() if s.strip()]
    exposures = [r['id'] for r in ledger_rows]
    records = [json.loads(s) for s in reserved_path.read_text(encoding='utf-8').splitlines() if s.strip()]
    reserved = [dict(id=r['id'], source_contributor=r['source_contributor'])
                for r in records if r['id'].startswith('nus_')]
    detail = audit_groups(groups, exposures, reserved)
    resolved = resolve_exposures(exact_index, ledger_rows)
    confirmed = [r['id'] for r in reserved if r['source_contributor'] in resolved['groups']]
    detail.update(exact_match_unmapped_rows=resolved['unmatched'], exact_match_ambiguous_rows=resolved['ambiguous'],
                  exact_match_exposed_contributors=len(resolved['groups']), confirmed_overlap_ids=confirmed,
                  resolved_group_audit_passed=not resolved['unmatched'] and not resolved['ambiguous'] and not confirmed)
    detail.update(audit_date='2027-01-01', disposition='Preserve original reservations. ID-only flags are resolved only when every ledger row maps uniquely by ID plus normalized body hash. Group checks do not certify independent test data.',
                  semantic_exposure_added=False, source_bodies_displayed=False)
    (reserved_path.parent / 'nus_group_audit_20270101.json').write_text(json.dumps(detail, indent=2)+'\n')
    report = {k:v for k,v in detail.items() if k not in ('affected_reserved_ids','unmapped_exposure_ids','confirmed_overlap_ids')}
    report.update(affected_reserved_rows=len(detail['affected_reserved_ids']),
                  duplicate_source_id_values=sum(v > 1 for v in source_id_counts.values()),
                  exposure_ids_with_multiple_contributors=sum(len(groups[i]) > 1 for i in set(exposures)),
                  confirmed_overlap_rows=len(confirmed), exposure_ledger_rows=len(ledger_rows),
                  mapping_policy='Conservative union of all contributors for repeated source IDs; IDs alone are not unique in this XML.',
                  unmapped_exposure_count=len(detail['unmapped_exposure_ids']),
                  input_sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in (source, ledger, reserved_path)},
                  limitation='This checks contributor overlap, not semantic independence or pretraining exposure. No labels or final split are assigned.')
    (ROOT / 'results/reserved_nus_group_audit.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
