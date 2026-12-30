"""Audit researcher-provided Enron annotations without importing urgency labels or text."""
import argparse
import csv
import hashlib
import io
import json
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SOURCE_URL='https://cs.ru.nl/~msappelli/data/AllDataENRON-transposed-final.csv'


def audit(raw):
    reader=csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter=';')
    header=next(reader)
    named=[(i,h.strip()) for i,h in enumerate(header) if h.strip()]
    names=[h for _,h in named]
    if len(set(names))!=len(names):raise ValueError('Duplicate named header')
    expected={'Id1','REA1','REA2','NumTA1','NumTA2'}|{f'T{n}TA{a}' for n in (1,2,3) for a in (1,2)}
    if not expected<=set(names):raise ValueError('Unexpected schema')
    rows=[];unnamed_nonempty=0
    for values in reader:
        if len(values)!=len(header):raise ValueError('Ragged CSV row')
        unnamed_nonempty+=sum(bool(v.strip()) for v,h in zip(values,header) if not h.strip())
        rows.append({h:values[i].strip() for i,h in named})
    if any(not r['Id1'].isdigit() for r in rows):raise ValueError('Non-numeric source ID')
    ids=Counter(r['Id1'] for r in rows)
    unique_rows=[r for r in rows if ids[r['Id1']]==1]
    response_labels={'accountable non-answer','immediate reply','postponed reply','ignore','{}',''}
    if any(r[f'REA{a}'] not in response_labels for r in rows for a in (1,2)):
        raise ValueError('Unexpected response category; inspect separately')
    def stats(subset):
        valid=[r for r in subset if r['REA1'] not in {'','{}'} and r['REA2'] not in {'','{}'}]
        return dict(rows=len(subset),response_expectation_counts={f'A{a}':dict(Counter(r[f'REA{a}'] for r in subset)) for a in (1,2)},
            valid_paired_response_rows=len(valid),exact_response_agreements=sum(r['REA1']==r['REA2'] for r in valid),
            both_immediate_reply=sum(r['REA1']==r['REA2']=='immediate reply' for r in valid),
            invalid_task_count_cells={f'A{a}':sum(not r[f'NumTA{a}'].isdigit() for r in subset) for a in (1,2)},
            time_sensitivity_codes={f'T{n}A{a}':dict(Counter(r[f'T{n}TA{a}'] or 'missing' for r in subset)) for n in (1,2,3) for a in (1,2)})
    return dict(source_url=SOURCE_URL,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        source_rows=len(rows),unique_source_ids=len(ids),duplicate_id_groups=sum(v>1 for v in ids.values()),
        excess_rows_over_unique_ids=len(rows)-len(ids),rows_with_repeated_id=sum(v for v in ids.values() if v>1),
        named_columns=names,unnamed_columns=len(header)-len(named),unnamed_nonempty_cells=unnamed_nonempty,
        all_rows=stats(rows),non_repeated_id_rows=stats(unique_rows),
        accepted_new_real_messages=0,accepted_urgency_labels=0,training_eligible=False,generation_eligible=False,
        receipt_timestamps_available=False,full_message_bodies_available=False,
        limitations=['Researcher human annotations use a different task taxonomy, not ActionSignal urgency gold.',
            'Numeric Enron MySQL IDs have not been matched to the local CMU archive paths.',
            'Repeated source IDs are quarantined for future matching; no first-row-wins deduplication.',
            'Time-sensitivity codes remain uninterpreted until their codebook is verified.',
            'Invalid task-count cells are reported, not coerced to zero.',
            'Task descriptions and subjects remain local and are not published or used for generation.',
            'Annotations belong to Enron, not an independent new source of messages.',
            'Distribution conditions for republishing the annotation CSV are not established; publish aggregates only.'])


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,default=ROOT/'data/external/sappelli_enron_audit_v1/source.csv')
    args=p.parse_args();report=audit(args.source.read_bytes())
    report['runner_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    (ROOT/'results/sappelli_annotation_audit.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ['source_rows','unique_source_ids','duplicate_id_groups','rows_with_repeated_id','accepted_new_real_messages']}))
    print(json.dumps(report['non_repeated_id_rows']))


if __name__=='__main__':main()
