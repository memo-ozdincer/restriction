"""Paper2 W2 Figure3b source: official released progressive continuation curves; not new training."""
import argparse,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
ap=argparse.ArgumentParser();ap.add_argument('--source',type=Path,default=P.parent/'ut_published_progressive'/'results');ap.add_argument('--out',type=Path,default=P/'published_curves');a=ap.parse_args()
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'svg.fonttype':'none'})
colors={'frozen':'#666666','clean':'#2166ac','noise':'#b2182b'}
labels={'frozen':'Released progressive','clean':'Clean continuation','noise':'Noise continuation'}
fig,axs=plt.subplots(2,2,figsize=(7.4,5.3),sharey=True)
for ax,w in zip(axs.flat,[32,128,512,1024]):
    n=None
    for mode in ('frozen','clean','noise'):
        d=json.loads((a.source/f'{mode}-{w}.json').read_text())
        if n is None:
            n=d['N'];bank=d['bank_hash']
        assert n==d['N'] and bank==d['bank_hash']
        c=np.array(d['case_correct'],dtype=bool)
        assert np.array_equal(c.sum(0),d['correct'])
        ax.plot(np.arange(1,c.shape[1]+1),100*c.mean(0),lw=1.8,label=labels[mode],color=colors[mode],alpha=.95)
        if all(t is not None for t in d['first_persistent']):
            pt=max(d['first_persistent'])
            ax.scatter([pt],[100],s=20,color=colors[mode],edgecolors='white',linewidths=.4,zorder=4)
    ax.set_title(f'{w}-bit inputs  |  n={n}',loc='left',fontsize=10.5,fontweight='semibold')
    ax.set_ylim(-2,105);ax.set_xlim(0,c.shape[1]+1)
    ax.set_yticks([0,25,50,75,100]);ax.grid(axis='y',color='#dedede',lw=.6)
    ax.set_xlabel('Recurrent iterations')
for ax in axs[:,0]:ax.set_ylabel('Exact full-word accuracy (%)')
handles,labs=axs[0,0].get_legend_handles_labels()
fig.legend(handles,labs,loc='upper center',ncol=3,frameon=False,bbox_to_anchor=(.52,.99),fontsize=9)
fig.subplots_adjust(left=.11,right=.97,bottom=.10,top=.87,wspace=.22,hspace=.5)
for suffix in ('.pdf','.png','.svg'):
    fig.savefig(str(a.out)+suffix,dpi=190,bbox_inches='tight')
