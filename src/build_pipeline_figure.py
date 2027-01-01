"""Public project diagram; no model inference or private data access."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.deps'))
import matplotlib
matplotlib.use('Agg')
matplotlib.rcParams['svg.fonttype']='none'
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,FancyArrowPatch


def main():
    out=ROOT/'visuals';out.mkdir(exist_ok=True)
    fig,ax=plt.subplots(figsize=(12,8));fig.patch.set_facecolor('#f5f8fc')
    ax.set(xlim=(0,12),ylim=(0,8));ax.axis('off')
    ink='#142c44';accent='#087e83'
    def box(x,y,w,h,title,subtitle,color='#e5edf7'):
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.08,rounding_size=0.12',
                                  facecolor=color,edgecolor='#63788c',linewidth=1.2))
        ax.text(x+w/2,y+h*.67,title,ha='center',va='center',fontsize=13,color=ink,fontweight='bold')
        ax.text(x+w/2,y+h*.29,subtitle,ha='center',va='center',fontsize=11,color=ink,linespacing=1.4)
    def arrow(a,b):
        ax.add_patch(FancyArrowPatch(a,b,arrowstyle='-|>',mutation_scale=13,color=accent,linewidth=1.7))
    ax.text(.2,7.65,'ActionSignal: one task, three model families',fontsize=21,fontweight='bold',color=ink)
    ax.text(.2,7.17,'Study design: matched general / targeted synthetic training for TF-IDF and GLiClass.',fontsize=12,color=ink)
    ax.text(.2,6.85,'Qwen uses fixed prompts; its direct and extraction variants share the same model family.',fontsize=12,color=ink)
    ax.text(.2,6.53,'Each branch produces a separate prediction; no ensemble is used.',fontsize=11,color=ink)
    box(.25,2.6,2.65,2.25,'Notification input','Subject + message\nVerified receipt, if known\nHebrew / English')
    positions=[5.35,4.05,2.75,1.45]
    labels=[('TF-IDF + logistic','CPU reference baseline'),('Fine-tuned GLiClass','Updated model weights'),
            ('Qwen direct','Zero-shot / three-shot'),('Qwen extraction + policy','Facts → deterministic time rule')]
    for y,(title,subtitle) in zip(positions,labels):box(4.2,y,3.55,.95,title,subtitle)
    box(9.0,2.6,2.65,2.25,'Urgency label','urgent\nnon_urgent\nunclear',color='#dff1ed')
    arrow((2.98,3.72),(3.5,3.72));ax.plot([3.5,3.5],[1.925,5.825],color=accent,linewidth=1.7)
    ax.plot([8.35,8.35],[1.925,5.825],color=accent,linewidth=1.7)
    for y in positions:
        arrow((3.5,y+.475),(4.1,y+.475));arrow((7.85,y+.475),(8.35,y+.475))
    arrow((8.35,3.72),(8.9,3.72))
    ax.text(.2,.85,'Current evidence: 36 reused real development messages + a separate 24-row synthetic diagnostic.',fontsize=12,color=ink)
    ax.text(.2,.42,'Independent real evaluation is pending. Invalid model outputs count as failures.',fontsize=12,fontweight='bold',color='#9c3d2c')
    fig.tight_layout(pad=.8)
    fig.savefig(out/'pipeline.svg',facecolor=fig.get_facecolor(),metadata={'Date':None})
    fig.savefig(out/'pipeline.png',dpi=140,facecolor=fig.get_facecolor())
    plt.close(fig)
    print('Wrote public pipeline SVG and PNG; no private data read.')


if __name__=='__main__':main()
