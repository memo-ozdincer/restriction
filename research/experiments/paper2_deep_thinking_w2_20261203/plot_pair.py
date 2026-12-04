import argparse,json,gzip
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
ap=argparse.ArgumentParser();ap.add_argument('--source',type=Path,default=P/'results');ap.add_argument('--out',type=Path,default=P/'paired_persistent');a=ap.parse_args()
style={'ordinary':('#666666','Ordinary'),'noise':('#dd8844','Noise'),'progressive':('#2864a0','Progressive'),'gain':('#438274','Gain penalty')}
data={m:json.load(gzip.open(a.source/m/'final-eval.json.gz','rt')) for m in style if (a.source/m/'final-eval.json.gz').exists()}
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'svg.fonttype':'none'})
fig,axs=plt.subplots(1,2,figsize=(7.8,3.8))
for ax,w in zip(axs,[512,1024]):
    vals={}
    for m,record in data.items():
        d=next(p for p in record['panels'] if p['width']==w and not p['perturbed'])
        vals[m]=np.array([d['horizon']+1 if v is None else v for v in d['first_persistent']])
        if m=='ordinary': bank=d['bank_hash'];n=d['N']
        else:assert d['bank_hash']==bank
    x=vals['ordinary']
    for m,y in vals.items():
        if m=='ordinary':continue
        c,l=style[m];ax.scatter(x,y,c=c,label=l,s=21,alpha=.75,linewidths=0)
    ax.plot([0,w+1],[0,w+1],c='#777777',ls='--',lw=.75,label='Equal time')
    ax.set_xlim(0,w+20);ax.set_ylim(0,w+20);ax.set_aspect('equal')
    ax.set_xlabel('Ordinary persistent-correct tick')
    ax.set_ylabel('Intervention persistent-correct tick')
    ax.set_title(f'{w}-bit inputs | n={n}',loc='left',fontsize=10.5,fontweight='semibold')
h,l=axs[0].get_legend_handles_labels();fig.legend(h,l,loc='upper center',ncol=4,frameon=False,bbox_to_anchor=(.5,1.02),fontsize=9)
fig.subplots_adjust(left=.1,right=.98,top=.82,bottom=.16,wspace=.36)
for s in ('.png','.svg','.pdf'):fig.savefig(str(a.out)+s,dpi=190,bbox_inches='tight')
