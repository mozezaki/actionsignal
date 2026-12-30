"""Produce balanced generation specifications, not generated or labeled messages."""
import argparse,json
from collections import Counter
from pathlib import Path
DOMAINS=['payments','appointments','deliveries_services','administration','personal_work']
def specs(groups=400):
    if groups%10:raise ValueError('Group count must be divisible by10 for matched language/domain balance')
    rows=[]
    for arm in ['general','targeted']:
        for i in range(groups):
            group=f'final_{arm}_{i:04d}';language=['he','en'][i%2];domain=DOMAINS[(i//2)%5]
            for label in ['urgent','non_urgent','unclear']:
                rows.append(dict(id=group+'_'+label,scenario_group=group,template_group=group,arm=arm,language=language,domain=domain,
                    requested_label=label,received_at=f'2027-01-{1+i%7:02d}T10:00:00+02:00',
                    focus=['deadline_relative_to_receipt','required_vs_optional','missing_context','urgency_word_decoy'][(i//10)%4],
                    status='specification_only',generation_status='not_generated',annotation_status='not_reviewed'))
    return rows
def main():
    p=argparse.ArgumentParser();p.add_argument('--groups-per-arm',type=int,default=400);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    if a.out.exists():raise FileExistsError('Never overwrite a frozen generation plan')
    rows=specs(a.groups_per_arm);a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(''.join(json.dumps(r)+'\n' for r in rows),encoding='utf-8')
    print(json.dumps({'planned_rows':len(rows),'actual_generated_rows':0,'arms':dict(Counter(r['arm'] for r in rows)),'languages':dict(Counter(r['language'] for r in rows))},indent=2))
if __name__=='__main__':main()
