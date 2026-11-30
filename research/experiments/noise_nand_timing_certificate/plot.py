import json,collections
from pathlib import Path
import numpy as np
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parent
G=collections.defaultdict(list)
for f in (ROOT/'results').glob('*.json'):
 r=json.loads(f.read_text());G[r['parameters'],r['mode']].append(r)
fig,axs=plt.subplots(1,3,figsize=(14,4.5),layout='constrained')
colors={'fixed':'#658abb','noise30':'#09877d','ce':'#b07b3c','ce_noise':'#ad3b78'}
names={'fixed':'Ordinary RL','noise30':'Noise RL','ce':'Terminal CE','ce_noise':'Noise CE'}
for p,ax in zip((22,58,593),axs):
 for method in ('fixed','noise30','ce','ce_noise'):
  rs=G.get((p,method))
  if not rs:continue
  x=np.linspace(0,8,321);y=[]
  # Each count is policy/operand pair; each bank repeated on same seeds.
  v=np.array([float('inf') if q is None else q/(r['meta']['depth']+1) for r in rs for z in r['rows'] for q in z['persistent_correct']])
  y=np.mean(v[None,:]<=x[:,None],axis=1)*100
  ax.plot(x,y,color=colors[method],label=names[method],lw=2)
 ax.axvline(2,color='black',ls='--',alpha=.5);ax.set_xlim(0,8);ax.set_ylim(0,103);ax.set_title(f'{p} parameters');ax.set_xlabel('Inference ticks / (depth + 1)');ax.grid(alpha=.2);ax.legend(loc='lower right',fontsize=9)
axs[0].set_ylabel('Outputs persistently correct (%)')
fig.suptitle('Time-to-correctness across frozen paired NAND circuits\nDashed: registered horizon; persistence observed only to 8×(depth+1)')
fig.savefig(ROOT/'timing.png',dpi=180)
