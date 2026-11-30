from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
p=Path(__file__).resolve().parent
settings=[('noise_efficiency_preservation',['frozen','fixed','skip','current','anchor','stepmatch','mix6','mix32'],'256','512','Acquired full-adder: all-parameter preservation'),
          ('fragility_readout_transfer',['frozen','full','head','random'],'32-random','64','Transplanted backbone: trainable parameter sets')]
fig,axs=plt.subplots(1,2,figsize=(11,4.9),sharey=True)
for ax,(folder,modes,key,tick,title) in zip(axs,settings):
 data=p/'results'/folder/'results'
 for m in modes:
  r=[json.loads((data/f'{m}-{i}.json').read_text()) for i in range(3)]
  if folder=='noise_efficiency_preservation':
   a=np.array([x['eval']['5-random']['4']['exact']*100 for x in r]);q=np.array([x['eval']['256']['random'][tick]['exact']*100 if 'random' in x['eval']['256'] else x['eval']['256'][tick]['random']['exact']*100 for x in r])
  else:
   a=np.array([x['eval']['5-random']['4']['exact']*100 for x in r]);q=np.array([x['eval'][key][tick]['exact']*100 for x in r])
  color='#087f8c' if m in ('mix32','head') else '#777e8b'
  ax.scatter(a,q,s=18,color=color,alpha=.35);ax.scatter(a.mean(),q.mean(),s=65,color=color,zorder=3)
  label={'mix32':'Mix 4/32','mix6':'Mix 4/6','stepmatch':'Matched step','head':'Readout only','random':'Random mask','current':'No first moment','skip':'Skip zero','fixed':'Ordinary','full':'Full ordinary','anchor':'Anchor','frozen':'Frozen'}[m]
  offset={'fixed':(6,7),'full':(6,7),'stepmatch':(-4,15),'mix6':(6,-6),'anchor':(6,10),'frozen':(-5,-12),'current':(-4,-14),'skip':(6,7),'mix32':(6,7),'head':(6,7),'random':(6,7)}[m]
  ax.annotate(label,(a.mean(),q.mean()),xytext=offset,textcoords='offset points',fontsize=8,color=color,ha='right' if offset[0]<0 else 'left')
 ax.set_xlim(80,94);ax.set_ylim(-4,106);ax.set_xlabel('Native 5-bit / 4-tick success (%)');ax.set_title(title,loc='left',fontweight='semibold',fontsize=10.5);ax.grid(alpha=.17);ax.spines[['top','right']].set_visible(False)
axs[0].set_ylabel('Whole-word long-width success (%)')
fig.suptitle('Learning faster without destroying the learned algorithm',fontweight='bold',fontsize=14)
fig.text(.5,.015,'Three continuations per arm; dots individual streams, larger dots means. Left 256-bit / 512 ticks; right 32-bit / 64 ticks.',ha='center',fontsize=8)
fig.tight_layout(rect=[0,.04,1,.90]);fig.savefig(p/'preservation_pareto.png',dpi=180,bbox_inches='tight')
