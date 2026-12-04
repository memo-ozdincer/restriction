"""All observed checkpoint clouds and non-dominated envelopes."""
from pathlib import Path
import csv,sys,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=Path(sys.argv[1]);r=list(csv.DictReader((p/'all_points.csv').open()))
fig,ax=plt.subplots(figsize=(8.0,5.4),layout='constrained')
colors={'pos_anchor':'#1976d2','rft_anchor':'#e69f00','signed_anchor':'#a21942'}
names={'pos_anchor':'Matched positive + anchor','rft_anchor':'Root-balanced RFT + anchor','signed_anchor':'Signed + anchor'}
for m,c in colors.items():
    a=np.array([(100*float(x['broad']),100*float(x['rare'])) for x in r if x['mode']==m])
    ax.scatter(*a.T,c=c,s=9,alpha=.12,linewidths=0)
    q=a[a[:,0].argsort()[::-1]];keep=np.r_[True,q[1:,1]>np.maximum.accumulate(q[:-1,1])];f=q[keep]
    ax.plot(*f.T,c=c,lw=2,label=names[m],marker='.',ms=4)
for x in [96.8,97.5]:
    ax.axvline(x,c='#555555',ls='--',lw=.9);ax.text(x+.015,1,f'{x:g}%',rotation=90,color='#555555',va='bottom',fontsize=8)
ax.set(xlabel='Exact native broad mean q (%)',ylabel='Exact native rare-root mean q (%)',title='TAC-1b: fixed-grid, all observed checkpoints');ax.set_xlim(95,98.65);ax.legend(loc='upper right',frameon=False);ax.grid(alpha=.15)
fig.savefig(p/'observed_pareto.png',dpi=200)
