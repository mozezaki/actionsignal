"""Paired source-family bootstrap for a fixed three-class macro-F1 difference."""
from collections import defaultdict
import math
import random

LABELS=('urgent','non_urgent','unclear')


def macro_f1(truth,prediction):
    scores=[]
    for label in LABELS:
        tp=sum(t==label and p==label for t,p in zip(truth,prediction))
        fp=sum(t!=label and p==label for t,p in zip(truth,prediction))
        fn=sum(t==label and p!=label for t,p in zip(truth,prediction))
        scores.append(2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0.)
    return sum(scores)/3


def quantile(values, probability):
    values=sorted(values);position=(len(values)-1)*probability
    lo=math.floor(position);hi=math.ceil(position)
    return values[lo]+(values[hi]-values[lo])*(position-lo)


def paired_family_bootstrap(truth,left,right,families,draws=5000,seed=42):
    if not truth or len({len(truth),len(left),len(right),len(families)})!=1:
        raise ValueError('Aligned nonempty arrays required')
    if any(t not in LABELS for t in truth):raise ValueError('Unknown gold label')
    if any(p not in LABELS+('invalid',) for p in list(left)+list(right)):raise ValueError('Unknown prediction')
    if draws<100:raise ValueError('At least100 bootstrap draws required')
    grouped=defaultdict(list)
    for i,family in enumerate(families):
        if not isinstance(family,str) or not family.strip():raise ValueError('Source family required')
        grouped[family].append(i)
    if len(grouped)<2:raise ValueError('At least two families required')
    groups=list(grouped.values());rng=random.Random(seed);deltas=[];missing_classes=0
    for _ in range(draws):
        indices=[i for _ in groups for i in rng.choice(groups)]
        gold=[truth[i] for i in indices]
        if set(gold)!=set(LABELS):missing_classes+=1
        deltas.append(macro_f1(gold,[right[i] for i in indices])-macro_f1(gold,[left[i] for i in indices]))
    return dict(metric='macro_f1',difference='right_minus_left',
        observed_delta=macro_f1(truth,right)-macro_f1(truth,left),
        percentile_95_interval=[quantile(deltas,.025),quantile(deltas,.975)],
        draws=draws,seed=seed,rows=len(truth),families=len(groups),
        draws_missing_at_least_one_class=missing_classes,
        resampling='families with replacement; same sampled rows for both models',
        absent_class_policy='fixed three-class macro-F1; absent class with no predictions contributes zero',
        limitation='Conditional on observed families and their grouping; not training-seed variability or proof of test independence.')
