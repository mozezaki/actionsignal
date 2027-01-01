"""Resolve SQL/XML control-character differences without exposing message bodies."""
import argparse
import hashlib
import json
import re
import zipfile
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path
from audit_downloaded_message_sources import sql_rows,normalized_key
ROOT=Path(__file__).resolve().parents[1]
def xml_compatible(text):
    return re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', ' ', text)
def main():
    p=argparse.ArgumentParser();p.add_argument('--sql',type=Path,required=True);a=p.parse_args()
    with zipfile.ZipFile(ROOT/'data/external/nus_real_audit_v1/source.zip') as z:
        root=ET.fromstring(z.read(next(n for n in z.namelist() if n.endswith('.xml'))))
    byid=defaultdict(set);bodies=set()
    for m in root.findall('message'):
        key=normalized_key(m.findtext('text','').strip());byid[m.get('id')].add(key);bodies.add(key)
    exact=resolved=unresolved=total=0
    for r in sql_rows(a.sql.read_text(encoding='utf-8-sig')):
        total+=1;text=r[5] or '';key=normalized_key(text)
        if key in bodies:exact+=1
        elif normalized_key(xml_compatible(text)) in byid[str(r[18])]:resolved+=1
        else:unresolved+=1
    report=dict(rows=total,exact_body_matches=exact,control_character_only_matches_same_source_id=resolved,
        unresolved=unresolved,new_messages_established=0,
        method='Replace XML-forbidden C0 control characters with spaces; require matching source ID and normalized full body.',
        source_sql_sha256=hashlib.sha256(a.sql.read_bytes()).hexdigest(),
        runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),semantic_review=False)
    (ROOT/'results/nus_sql_overlap_resolution.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
