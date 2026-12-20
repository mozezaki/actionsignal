"""Check public data integrity and aggregate metric consistency; stdlib only."""
import hashlib,json
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
fps=json.loads((ROOT/'data/input_fingerprints.json').read_text())
for name,expected in fps.items():
    rows=[json.loads(s) for s in (ROOT/name).read_text(encoding='utf-8').splitlines()]
    n=90 if 'original_v2' in name else 15
    assert len(rows)==n and Counter(r['label'] for r in rows)==dict.fromkeys(['urgent','non_urgent','unclear'],n//3)
    assert len({r['id'] for r in rows})==n and len({r['text'].strip().lower() for r in rows})==n
    assert all(r['source_type']=='synthetic' for r in rows)
    canonical=json.dumps([{k:r.get(k) for k in ['id','text','subject','received_at','label','template_group']} for r in rows],ensure_ascii=False,sort_keys=True).encode()
    assert hashlib.sha256(canonical).hexdigest()==expected
s=json.loads((ROOT/'results/summary.json').read_text())
for c in s['cohorts'].values():
    for r in c['results'].values():
        cm=r['confusion_matrix'];assert sum(map(sum,cm))==c['n']
        assert abs(sum(cm[i][i] for i in range(3))/c['n']-r['accuracy'])<1e-12
        for i,label in enumerate(r['label_order']):assert sum(cm[i])==c['classes'][label]
        f=[]
        for i in range(3):
            denom=sum(cm[i])+sum(row[i] for row in cm)
            f.append(2*cm[i][i]/denom if denom else 0)
        assert abs(sum(f)/3-r['metrics']['macro avg']['f1-score'])<1e-12
assert not s['independent_test_evaluated']
print('Validated 210 synthetic rows, canonical inputs, class support, accuracy and macro-F1 for all published runs.')
