"""Audit redacted additions against development and reserved references without displaying text."""
import argparse
import hashlib
import json
from pathlib import Path
from audit_real_scale_families import load,norm
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

ROOT=Path(__file__).resolve().parents[1]


def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--base',type=Path,required=True)
    parser.add_argument('--review',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    if args.out.exists():raise FileExistsError('Preserve audit runs')
    additions=[r for r in load(args.review) if r['decision']=='keep']
    base=load(args.base)
    reserved=load(ROOT/'data/private/fresh_public_review_v1/candidates.jsonl')
    n=len(additions)
    allrows=additions+base+reserved
    x=TfidfVectorizer(analyzer='char_wb',ngram_range=(3,5)).fit_transform([norm(r['text']) for r in allrows])
    sim=cosine_similarity(x[:n],x,dense_output=False).tocoo()
    links=[]
    for i,j,value in zip(sim.row,sim.col,sim.data):
        if value<.90 or j==i or (j<n and j<i):continue
        links.append(dict(candidate_id=additions[int(i)]['id'],reference_id=allrows[int(j)]['id'],
                          reference_kind='reserved' if j>=n+len(base) else 'addition' if j<n else 'development',similarity=float(value)))
    args.out.mkdir(parents=True)
    (args.out/'links.json').write_text(json.dumps(links,indent=2)+'\n',encoding='utf-8')
    report=dict(repaired_kept_rows=n,base_rows=len(base),reserved_rows_automatically_compared=len(reserved),
                similarity_threshold=.90,links=len(links),linked_candidate_count=len({r['candidate_id'] for r in links}),
                base_sha256=digest(args.base),review_sha256=digest(args.review),runner_sha256=digest(Path(__file__)),
                reserved_semantic_review=False,private_nine_read=False,
                limitations=['Character similarity with numeric masking is not semantic independence certification.',
                             'No private or reserved text is displayed or published. Source-group overlap remains.'])
    for path in [args.out/'summary.json',ROOT/'results/real_contact_repair_overlap.json']:
        path.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
