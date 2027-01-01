"""Check the fictional extension against frozen synthetic arms; no real inputs."""
import hashlib,json,re
from collections import Counter
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
ROOT=Path(__file__).resolve().parents[1]
def load(p):return [json.loads(s) for s in p.read_text(encoding='utf-8').splitlines() if s.strip()]
def norm(text):return ' '.join(text.casefold().split())
def masked(text):return re.sub(r'\d+(?:[.,:/-]\d+)*','[number]',norm(text))
def main():
    oldpaths=[ROOT/'data/synthetic/matched2400_v1'/f'{arm}.jsonl' for arm in ['general','targeted']]
    old=[r for p in oldpaths for r in load(p)];newpath=ROOT/'data/generated/synthetic_extension_600_v1/candidates.jsonl';new=load(newpath)
    assert len(old)==2400 and len(new)==600 and all(r['source_type']=='synthetic' for r in old+new)
    oldtexts={norm(r['text']) for r in old};newtexts=[norm(r['text']) for r in new]
    collisions=sum(t in oldtexts for t in newtexts)
    assert collisions==0 and len(set(newtexts))==600
    texts=[masked(r['text']) for r in old+new];x=TfidfVectorizer(analyzer='char_wb',ngram_range=(3,5)).fit_transform(texts)
    sim=cosine_similarity(x[2400:],x[:2400],dense_output=False).tocoo()
    near=[(int(i),int(j)) for i,j,v in zip(sim.row,sim.col,sim.data) if v>=.90]
    summary=dict(frozen_rows=2400,extension_rows=600,combined_distinct_bodies=len(set(oldtexts)|set(newtexts)),
        exact_cross_inventory_collisions=collisions,extension_numeric_masked_unique_bodies=len(set(texts[2400:])),
        cross_inventory_near_pairs_at_090=len(near),extension_rows_in_near_cross_pairs=len({i for i,j in near}),
        extension_scenario_families=len({r['scenario_family'] for r in new}),
        candidate_sha256=hashlib.sha256(newpath.read_bytes()).hexdigest(),
        frozen_arm_sha256={p.stem:hashlib.sha256(p.read_bytes()).hexdigest() for p in oldpaths},
        runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        limitations=['Distinct text and low character similarity do not prove independent scenarios or natural language diversity.',
            'The 600 rows remain deterministic variants of 50 bilingual scenario families.',
            'No real-source text or evaluation data are read by this audit.'])
    (ROOT/'results/synthetic_extension_overlap_audit.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8');print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
