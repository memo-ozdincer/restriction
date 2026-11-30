import json,collections,math
from pathlib import Path
import numpy as np
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parent
G=collections.defaultdict(list)
for f in (R/'results').glob('*.json'):
 r=json.loads(f.read_text());G[r['width'],r['mode']].append(r)
fig,ax=plt.subplots(figsize=(10,5.4),layout='constrained')
modes=('fixed','noise30','ce','ce_noise');labels=('Ordinary RL','Noise RL','Ordinary CE','Noise CE');colors=('#808896','#087e8b','#c78b4e','#7950a0')
for w,x in [(2,0),(4,1)]:
 for j,(m,l,c) in enumerate(zip(modes,labels,colors)):
  rs=G[w,m];n=len(rs);k=sum(r['passed'] for r in rs);p=k/n;z=1.95996398454;den=1+z*z/n;cen=(p+z*z/(2*n))/den;h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den;lo,hi=max(0,cen-h),min(1,cen+h);pos=x+(j-1.5)*.19
  ax.bar(pos,100*p,.16,color=c,label=l if w==2 else None);ax.errorbar(pos,100*p,yerr=[[100*max(0,p-lo)],[100*max(0,hi-p)]],color='#222',capsize=3,fmt='none');ax.text(pos,100*p+2,f'{k}/20',ha='center',va='bottom',fontsize=9)
ax.set_xticks([0,1],['22 parameters','58 parameters']);ax.set_ylim(0,105);ax.set_ylabel('Independent models passing entire battery (%)');ax.set_title('Fresh paired initializations: exhaustive NAND execution battery');ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True);ax.legend(loc='upper center',ncol=4,frameon=False);fig.savefig(R/'reliability.png',dpi=180)
