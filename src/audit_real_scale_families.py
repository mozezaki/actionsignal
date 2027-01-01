"""Private similarity screening; expose counts, never reserved message bodies."""
import argparse,hashlib,json,re
from collections import Counter
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
ROOT=Path(__file__).resolve().parents[1]
def load(p):return [json.loads(s) for s in p.read_text(encoding='utf-8').splitlines() if s.strip()]
def norm(text):
    text=re.sub(r'\d+(?:[.,:/-]\d+)*','[NUMBER]',text.lower())
    return ' '.join(text.split())
def main():
    p=argparse.ArgumentParser();p.add_argument('--pool',type=Path,required=True);a=p.parse_args()
    rows=load(a.pool/'candidates.jsonl');reserved=load(ROOT/'data/private/fresh_public_review_v1/candidates.jsonl')
    texts=[norm(r['text']) for r in rows+reserved];n=len(rows)
    x=TfidfVectorizer(analyzer='char_wb',ngram_range=(3,5),min_df=1).fit_transform(texts)
    parents=list(range(n));edges=[];reserved_links=[]
    def find(v):
        while parents[v]!=v:parents[v]=parents[parents[v]];v=parents[v]
        return v
    def union(i,j):
        i,j=find(i),find(j)
        if i!=j:parents[max(i,j)]=min(i,j)
    for start in range(0,n,128):
        sim=cosine_similarity(x[start:min(start+128,n)],x,dense_output=False).tocoo()
        for i,j,value in zip(sim.row,sim.col,sim.data):
            i=int(i)+start;j=int(j)
            if value<.90:continue
            if j<n and i<j:union(i,j);edges.append(dict(a=rows[i]['id'],b=rows[j]['id'],similarity=round(float(value),6)))
            elif j>=n:reserved_links.append(dict(candidate_id=rows[i]['id'],reserved_id=reserved[j-n]['id'],similarity=round(float(value),6)))
    groups=Counter(find(i) for i in range(n));flagged={r['candidate_id'] for r in reserved_links}
    linked_groups={find(i) for i,r in enumerate(rows) if r['id'] in flagged}
    records=[dict(id=r['id'],similarity_family='real_scale_'+str(find(i)),family_size=groups[find(i)],reserved_similarity_hold=find(i) in linked_groups,source_group=r['source_group']) for i,r in enumerate(rows)]
    out=a.pool/'family_audit';out.mkdir(exist_ok=False)
    for name,data in [('families',records),('similarity_edges',edges),('reserved_similarity_links',reserved_links)]:
        (out/(name+'.jsonl')).write_text(''.join(json.dumps(r)+'\n' for r in data),encoding='utf-8')
    report=dict(rows=n,exact_numeric_masked_bodies=len(set(texts[:n])),similarity_threshold=.90,
        similarity_components=len(groups),singleton_components=sum(v==1 for v in groups.values()),
        repeated_components=sum(v>1 for v in groups.values()),rows_in_repeated_components=sum(v for v in groups.values() if v>1),
        largest_component=max(groups.values()),near_duplicate_pairs=len(edges),
        reserved_links=len(reserved_links),direct_reserved_linked_rows=len(flagged),
        reserved_linked_component_rows=sum(r['reserved_similarity_hold'] for r in records),
        components_without_reserved_links=len(groups)-len(linked_groups),
        candidate_sha256=hashlib.sha256((a.pool/'candidates.jsonl').read_bytes()).hexdigest(),
        runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        reserved_semantic_review=False,private_nine_read=False,
        limitations=['Numeric masking and character similarity flag candidate families; they are not semantic duplicate certification.',
            'Keep source contributor/mailbox groups and similarity families together in any future split.',
            'Linked components remain development-only and are held from future independent evaluation.',
            'Reserved texts were compared automatically and never displayed for semantic review.'])
    for path in [out/'summary.json',ROOT/'results/real_scale_family_audit.json']:path.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
