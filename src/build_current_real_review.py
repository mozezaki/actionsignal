"""Export a private working inventory and preserve compatible prior browser decisions."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from build_real_scale_review import render

FIELDS=['id','source','source_group','similarity_family','subject','text','received_at',
        'source_sent_at','source_message_time','label','label_origin','reason']


def load(path):
    return [json.loads(s) for s in path.read_text(encoding='utf-8').splitlines() if s.strip()]


def compatible_legacy(rows,path):
    current={r['id']:r for r in rows}
    old=load(path)
    ids=[r['id'] for r in old if r['id'] in current and
         r.get('text')==current[r['id']].get('text') and r.get('subject')==current[r['id']].get('subject')]
    return dict(hash=hashlib.sha256(path.read_bytes()).hexdigest(),ids=ids)


def cell(value):
    value='' if value is None else str(value)
    return "'"+value if value.lstrip().startswith(('=','+','-','@')) else value


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--input',type=Path,required=True)
    parser.add_argument('--previous',type=Path,action='append',default=[])
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    if args.out.exists():raise FileExistsError('Preserve previous export bundles')
    rows=load(args.input)
    legacy=[compatible_legacy(rows,p) for p in args.previous]
    data=[{k:r.get(k) for k in FIELDS} for r in rows]
    args.out.mkdir(parents=True)
    sha=hashlib.sha256(args.input.read_bytes()).hexdigest()
    html=args.out/'ActionSignal_Real_Expansion_20270101.html'
    html.write_text(render(data,sha,legacy),encoding='utf-8')
    target=args.out/'ActionSignal_Real_Expansion_20270101.csv'
    fields=FIELDS+['human_label','human_decision','training_eligible','final_test_eligible','public_release_approved','generation_input_allowed']
    with target.open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader()
        for row in data:
            values=dict(row,human_label='',human_decision='',training_eligible='false',final_test_eligible='false',public_release_approved='false',generation_input_allowed='false')
            writer.writerow({k:cell(values[k]) for k in fields})
    summary=dict(rows=len(rows),inventory_sha256=sha,legacy_compatible_decisions=[len(r['ids']) for r in legacy],
                 human_labels_added=0,training_rows_added=0,final_test_rows_added=0,
                 note='Legacy decisions are read only from matching local browser storage and only for unchanged subject/text pairs. Prior storage is never deleted.')
    (args.out/'manifest.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
