"""Visualize strict historical optimizer replay; no training."""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=Path(__file__).resolve().parent
fig,axs=plt.subplots(3,1,figsize=(10,8.4))
for ax,name,title in zip(axs,('acquisition','loss','immediate'),('Snapshot reuse: acquisition','Independent noise: loss and rediscovery','Snapshot reuse: further continuation')):
 rows=json.loads((p/'results'/f'{name}.json').read_text())['records']
 x=np.array([r['update'] for r in rows]); y=np.array([r['evaluation']['long18']['exact_mean_success']*100 for r in rows]); fresh=np.array([r['evaluation']['fresh18']['exact_mean_success']*100 for r in rows]); native=np.array([r['evaluation']['native6']['exact_mean_success']*100 for r in rows]); mark=np.array([r['evaluation']['mark']['signature'] for r in rows])
 ax.plot(x,native,'--',color='#787f88',lw=1.5,label='Native 6 ticks')
 ax.plot(x,y,'-o',color='#087f8c',lw=2,ms=3,label='Long 18 ticks')
 ax.plot(x,fresh,':',color='#e18329',lw=1.6,label='Independent fresh bank')
 ax.scatter(x[mark],y[mark],s=36,facecolors='none',edgecolors='#57398d',label='Portable mark detected',zorder=4)
 nonzero=np.array([not r.get('zero_gradient',True) for r in rows])
 ax.scatter(x[nonzero],np.full(nonzero.sum(),8),marker='|',s=190,color='#b82842',label='Nonzero current gradient',zorder=5)
 ax.set_ylim(0,105);ax.set_xlim(x[0],x[-1]);ax.set_title(title,loc='left',fontweight='semibold');ax.set_ylabel('Exact success (%)')
 ax.spines[['right','top']].set_visible(False);ax.grid(axis='y',alpha=.17)
 ax.set_xlabel('Training update')
handles,labels=axs[0].get_legend_handles_labels()
fig.legend(handles,labels,ncol=3,loc='upper center',bbox_to_anchor=(.5,.95),frameon=False,fontsize=9)
fig.suptitle('A learned computation appears and disappears during optimizer drift',fontsize=13,fontweight='bold',y=.99)
fig.tight_layout(rect=[0,0,1,.89]);fig.savefig(p/'transition_dynamics.png',dpi=180,bbox_inches='tight')
