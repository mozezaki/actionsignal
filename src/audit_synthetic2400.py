"""Check the frozen training bundle; quantify repetition instead of hiding it."""
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from statistics import mean, median
from action_policy import decide

ROOT=Path(__file__).resolve().parents[1]

def validate(rows):
    assert len(rows)==2400
    assert len({r['id'] for r in rows})==2400
    assert len({' '.join(r['text'].casefold().split()) for r in rows})==2400
    for r in rows:
        assert r['split']=='train' and r['source_type']=='synthetic'
        assert r['human_approved'] is False and r['training_eligible'] is True
        assert r['label'] in ['urgent','non_urgent','unclear']
        assert r['language'] in ['he','en']
        assert '\ufffd' not in r['text'] and '???' not in r['text']
        if r.get('generation_method')=='controlled_bilingual_template_instantiation':
            assert decide(r['authored_facts'])==r['label']
            assert r['evidence'] in r['text']
            assert r['authored_facts']['received_at']==(r['received_at'] or None)
            assert r['individually_semantically_reviewed'] is False
            if r['language']=='he': assert re.search('[\u0590-\u05ff]',r['text'])
    for arm in ['general','targeted']:
        a=[r for r in rows if r['arm']==arm]
        assert len(a)==1200
        assert set(Counter(r['label'] for r in a).values())=={400}
        assert set(Counter(r['language'] for r in a).values())=={600}
        assert set(Counter(r['domain'] for r in a).values())=={240}

def main():
    bundle=ROOT/'data/synthetic/matched2400_v1'
    manifest=json.loads((bundle/'manifest.json').read_text())
    rows=[]
    for arm in ['general','targeted']:
        raw=(bundle/f'{arm}.jsonl').read_bytes()
        assert hashlib.sha256(raw).hexdigest()==manifest['arm_sha256'][arm]
        rows.extend(json.loads(s) for s in raw.decode('utf-8').splitlines())
    validate(rows)
    masked=[' '.join(re.sub(r'\d+','#',r['text'].casefold()).split()) for r in rows]
    counts=Counter(masked)
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    from scipy.sparse import triu
    vector=TfidfVectorizer(analyzer='char',ngram_range=(5,5)).fit_transform(masked)
    sim=triu(cosine_similarity(vector,dense_output=False),k=1).tocoo()
    flags=[(int(i),int(j)) for i,j,s in zip(sim.row,sim.col,sim.data) if s>=0.90]
    flagged={i for pair in flags for i in pair}
    fresh=[r for r in rows if r.get('generation_method')=='controlled_bilingual_template_instantiation']
    report=dict(rows=2400,passed=True,exact_duplicate_bodies=0,
        unique_digit_masked_bodies=len(counts),digit_masked_repeated_groups=sum(n>1 for n in counts.values()),
        digit_masked_repeated_rows=sum(n for n in counts.values() if n>1),
        character_5gram_tfidf_cosine_threshold=.90,near_duplicate_candidate_pairs=len(flags),
        rows_in_near_duplicate_candidates=len(flagged),
        new_batch_template_families=len({r['template_group'] for r in fresh}),
        authored_policy_checks=len(fresh),independent_semantic_checks=0,
        lengths={arm:{'mean_characters':mean(len(r['text']) for r in rows if r['arm']==arm),
                      'median_characters':median(len(r['text']) for r in rows if r['arm']==arm)} for arm in ['general','targeted']},
        scope='training data only; no evaluation messages read',
        interpretation='Near duplicates are expected controlled variants, retained with family IDs. Row count is not independent scenario count.')
    (ROOT/'results/synthetic2400_quality.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
