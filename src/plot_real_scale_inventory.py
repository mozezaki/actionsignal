"""Plot public aggregate counts; no real text or per-message predictions are read."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
def main():
    report=json.loads((ROOT/'results/real_scale_provisional_inventory.json').read_text(encoding='utf-8'))
    labels=['urgent','non_urgent','unclear'];names=['Urgent','Non-urgent','Unclear'];values=[report['labels'].get(k,0) for k in labels]
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'svg.hashsalt':'actionsignal-real-scale-v1'})
    fig,axes=plt.subplots(1,2,figsize=(11,4.8),gridspec_kw={'width_ratios':[1.3,1]})
    fig.suptitle(f"{report['provisional_real_representatives']:,} real-source development examples",fontsize=18,fontweight='bold',x=.08,ha='left')
    axes[0].bar(names,values,color=['#c76725','#225b91','#778899'])
    axes[0].set_title('Provisional labels',loc='left');axes[0].set_ylabel('Messages')
    for i,v in enumerate(values):axes[0].text(i,v+max(values)*.025,f'{v:,}',ha='center',fontweight='bold')
    axes[0].set_ylim(0,max(values)*1.18)
    sources=report['sources'];counts=[sources.get('NUS English 2015 XML',0),sources.get('user_supplied_enron_csv',0)]
    axes[1].bar(['NUS SMS','Enron email'],counts,color=['#356d81','#8098a6'])
    axes[1].set_title('Sources after filtering',loc='left')
    for i,v in enumerate(counts):axes[1].text(i,v+max(counts)*.025,f'{v:,}',ha='center',fontweight='bold')
    axes[1].set_ylim(0,max(counts)*1.18)
    for ax in axes:
        ax.spines[['top','right']].set_visible(False);ax.yaxis.grid(True,alpha=.18);ax.set_axisbelow(True)
    fig.text(.08,.05,'AI suggestions plus explicit assistant corrections; no independent human gold.\nEnriched historical sources; one representative per detected similarity family. Not a final test.',fontsize=9,color='#425466')
    fig.subplots_adjust(left=.08,right=.98,top=.78,bottom=.23,wspace=.32)
    out=ROOT/'visuals/real_scale_inventory.svg';fig.savefig(out,metadata={'Date':None},facecolor='white')
    preview=ROOT/'data/generated/real_scale_inventory_preview.png';preview.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(preview,dpi=150,facecolor='white');plt.close(fig)
    print('Created aggregate-only inventory figure.')
if __name__=='__main__':main()
