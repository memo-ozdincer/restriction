"""Matched-active-work W2 publication diagnostic figures."""
import argparse,gzip,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
a=argparse.ArgumentParser();a.add_argument('--source',type=Path,default=P/'results');a.add_argument('--out',type=Path,default=P/'factorial_curves');a=a.parse_args()
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'svg.fonttype':'none'})
styles={'ordinary':('#666666','Ordinary','--'),'progressive':('#2864a0','Progressive','-'),'noise':('#dd8844','Noise','--'),'combined':('#b2182b','Progressive + noise','-'),'gain':('#438274','Local gain penalty',':')}
data={m:json.load(gzip.open(a.source/m/'final-eval.json.gz','rt')) for m in styles if (a.source/m/'final-eval.json.gz').exists()}
fig,axs=plt.subplots(2,2,figsize=(8.1,5.8),sharey=True)
for ax,w in zip(axs.flat,[32,128,512,1024]):
    n=None;d0=None
    for m,(c,label,linestyle) in styles.items():
        if m not in data:continue
        d=next(p for p in data[m]['panels'] if p['width']==w and not p['perturbed'])
        if n is None:n=d['N'];bank=d['bank_hash'];d0=d
        assert n==d['N'] and bank==d['bank_hash']
        err=np.array(d['case_errors'])
        assert np.array_equal((err==0).sum(0),d['exact'])
        ax.plot(np.arange(1,err.shape[1]+1),100*(err==0).mean(0),lw=1.7,label=label,color=c,ls=linestyle)
        if all(t is not None for t in d['first_persistent']):
            pt=max(d['first_persistent']);ax.scatter([pt],[100],s=18,color=c,edgecolors='white',linewidths=.4,zorder=4)
    ax.set_title(f'{w}-bit inputs  |  n={n}',loc='left',fontsize=10.5,fontweight='semibold')
    ax.set_ylim(-2,105);ax.set_xlim(0,d0['horizon']+1)
    ax.set_yticks([0,25,50,75,100]);ax.grid(axis='y',color='#dedede',lw=.6)
    ax.set_xlabel('Recurrent iterations')
    if w==512:ax.axvline(237,c='#aaaaaa',ls=':',lw=.9)
for ax in axs[:,0]:ax.set_ylabel('Exact full-word accuracy (%)')
handles,labs=axs[0,0].get_legend_handles_labels()
fig.legend(handles,labs,loc='upper center',ncol=3,frameon=False,bbox_to_anchor=(.52,1.01),fontsize=9)
fig.subplots_adjust(left=.11,right=.97,bottom=.15,top=.83,wspace=.22,hspace=.5)
if 'combined' not in data:fig.text(.51,.035,'Progressive + noise diverged (nonfinite loss); no evaluation checkpoint.',ha='center',fontsize=9,color='#b2182b')
for suffix in ('.pdf','.png','.svg'):fig.savefig(str(a.out)+suffix,dpi=190,bbox_inches='tight')
