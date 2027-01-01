"""Build conservative split groups; publish counts, never private or reserved bodies."""
import argparse
import hashlib
import json
from collections import Counter,defaultdict
from pathlib import Path
from audit_real_scale_families import load,norm

ROOT=Path(__file__).resolve().parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def group_rows(rows,near_edges,linked_ids):
    """Union source groups, known families and fresh similarity edges transitively."""
    if not rows or len({r['id'] for r in rows})!=len(rows):
        raise ValueError('Empty inventory or duplicate IDs')
    if any(not r.get('source_group') or not r.get('similarity_family') for r in rows):
        raise ValueError('Missing source/family metadata; do not create false singletons')
    index={r['id']:i for i,r in enumerate(rows)}
    parents=list(range(len(rows)))
    def find(i):
        while parents[i]!=i:
            parents[i]=parents[parents[i]];i=parents[i]
        return i
    def union(i,j):
        i,j=find(i),find(j)
        if i!=j:parents[max(i,j)]=min(i,j)
    first={}
    for i,row in enumerate(rows):
        for kind in ['source_group','similarity_family']:
            key=(kind,row[kind])
            if key in first:union(i,first[key])
            else:first[key]=i
    for left,right in near_edges:union(index[left],index[right])
    if not set(linked_ids)<=index.keys():raise ValueError('Unknown reserved-link candidate')
    members=defaultdict(list)
    for row in rows:members[find(index[row['id']])].append(row)
    groups=[];assignments=[]
    for cluster in members.values():
        ids=sorted(r['id'] for r in cluster)
        gid='split_'+hashlib.sha256('\n'.join(ids).encode()).hexdigest()[:24]
        held=bool(set(ids)&set(linked_ids))
        groups.append(dict(group_id=gid,rows=len(cluster),source_groups=len({r['source_group'] for r in cluster}),
                           labels=dict(Counter(r['label'] for r in cluster)),reserved_overlap_hold=held))
        assignments.extend(dict(id=r['id'],split_group=gid,reserved_overlap_hold=held,
                                final_test_eligible=False,split_assigned=False) for r in cluster)
    return sorted(groups,key=lambda r:r['group_id']),sorted(assignments,key=lambda r:r['id'])


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--input',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--report-name',required=True)
    args=parser.parse_args()
    if not args.report_name.replace('_','').isalnum():raise ValueError('Invalid report name')
    public=ROOT/'results'/(args.report_name+'.json')
    if args.out.exists() or public.exists():raise FileExistsError('Preserve prior audits')
    rows=load(args.input)
    reserved_path=ROOT/'data/private/fresh_public_review_v1/candidates.jsonl'
    records_path=ROOT/'data/private/fresh_public_review_v1/source_records.jsonl'
    reserved=load(reserved_path);records=load(records_path)
    if len(reserved)!=60 or {r['id'] for r in reserved}!={r['id'] for r in records}:
        raise ValueError('Reserved reference identities changed')
    reserved_groups={'nus:'+r['source_contributor'] for r in records if r.get('source_contributor')}
    reserved_groups|={'enron:'+r['source_mailbox'] for r in records if r.get('source_mailbox')}
    source_linked={r['id'] for r in rows if r['source_group'] in reserved_groups}
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    texts=[norm(r['text']) for r in rows+reserved];n=len(rows)
    x=TfidfVectorizer(analyzer='char_wb',ngram_range=(3,5)).fit_transform(texts)
    edges=[];reserved_links=[]
    for start in range(0,n,128):
        sim=cosine_similarity(x[start:min(start+128,n)],x,dense_output=False).tocoo()
        for i,j,value in zip(sim.row,sim.col,sim.data):
            i=int(i)+start;j=int(j)
            if value<.90:continue
            if j<n and i<j:
                edges.append(dict(left=rows[i]['id'],right=rows[j]['id'],similarity=round(float(value),6)))
            elif j>=n:
                reserved_links.append(dict(candidate_id=rows[i]['id'],reserved_id=reserved[j-n]['id'],similarity=round(float(value),6)))
    directly_linked=source_linked|{r['candidate_id'] for r in reserved_links}
    groups,assignments=group_rows(rows,[(e['left'],e['right']) for e in edges],directly_linked)
    labels=Counter(r['label'] for r in rows)
    report=dict(rows=n,labels=dict(labels),source_groups=len({r['source_group'] for r in rows}),
        known_similarity_families=len({r['similarity_family'] for r in rows}),
        exact_normalized_bodies=len({' '.join(r['text'].lower().split()) for r in rows}),
        numeric_masked_bodies=len(set(texts[:n])),similarity_threshold=.90,
        near_duplicate_pairs=len(edges),near_duplicate_linked_rows=len({e[k] for e in edges for k in ['left','right']}),
        conservative_split_groups=len(groups),largest_group=max(g['rows'] for g in groups),
        group_size_histogram=dict(Counter(str(g['rows']) for g in groups)),
        multi_source_group_components=sum(g['source_groups']>1 for g in groups),
        groups_with_each_label={label:sum(g['labels'].get(label,0)>0 for g in groups) for label in labels},
        groups_with_all_three_labels=sum(all(g['labels'].get(k,0)>0 for k in ['urgent','non_urgent','unclear']) for g in groups),
        urgent_count_by_source=dict(Counter(r['source'] for r in rows if r['label']=='urgent')),
        source_group_overlap_rows=len(source_linked),reserved_similarity_links=len(reserved_links),
        direct_reserved_linked_rows=len(directly_linked),
        propagated_reserved_hold_rows=sum(a['reserved_overlap_hold'] for a in assignments),
        development_exposed_rows=sum(bool(r.get('development_exposed')) for r in rows),
        human_approved_rows=sum(bool(r.get('human_approved')) for r in rows),
        training_rows_added=0,final_test_rows_added=0,split_assigned=False,
        input_sha256=digest(args.input),reserved_candidate_sha256=digest(reserved_path),
        reserved_source_records_sha256=digest(records_path),runner_sha256=digest(Path(__file__)),
        reserved_semantic_review=False,private_nine_read=False,
        limitations=['Conservative connected groups join source contributor/mailbox, existing families and character similarity; they are not certified semantic independence.',
            'Historical public sources may occur in model pretraining; this audit cannot establish pretraining independence.',
            'All current inventory rows are development-exposed AI annotations. Grouping does not make any row an independent test example.',
            'Reserved text is used only by automated overlap comparison, never displayed or passed to a language model.',
            'No input label, timestamp, approval flag or source inventory is modified; no split is assigned.'])
    args.out.mkdir(parents=True)
    for name,data in [('groups',groups),('assignments',assignments),('similarity_edges',edges),('reserved_links',reserved_links)]:
        (args.out/(name+'.jsonl')).write_text(''.join(json.dumps(r)+'\n' for r in data),encoding='utf-8')
    for path in [args.out/'summary.json',public]:path.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
