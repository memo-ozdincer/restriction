"""Plot primary exact greedy results from the tracked compact archives."""
import json,tarfile
from pathlib import Path
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parent

def load(exp,name):
    with tarfile.open(ROOT.parent/exp/'results.tar.gz','r:gz') as f:
        matches=[m for m in f.getmembers() if m.name.endswith('/'+name+'.json')]
        assert len(matches)==1,(exp,name,matches)
        return json.load(f.extractfile(matches[0]))

fig,ax=plt.subplots(1,3,figsize=(13.5,4.2),layout='constrained')
colors={'frozen':'#636363','clean':'#426cbd','noise':'#17834d','fixed':'#426cbd','noise10':'#d59220','noise30':'#bd3e53'}
for a,w in zip(ax[:2],[512,1024]):
    for mode,label in [('frozen','Published frozen'),('clean','Ordinary continuation'),('noise','Noise continuation')]:
        d=load('ut_published_progressive',f'{mode}-{w}')
        a.plot(range(1,d['horizon']+1),[100*c/d['N'] for c in d['correct']],label=label,color=colors[mode],lw=2)
        a.axvline(d['peak_tick'],ls=':',color=colors[mode],alpha=.7)
    a.set_title(f'{w}-bit prefix sum (n={d["N"]})'); a.set_xlabel('Recurrent loops');a.set_ylim(-2,103);a.set_ylabel('Whole-answer exact (%)');a.grid(alpha=.2)
ax[0].legend(loc='upper left',fontsize=8)
for mode,label in [('frozen','Published frozen'),('fixed','Ordinary continuation'),('noise10','Noise 0.1'),('noise30','Noise 0.3')]:
    d=load('ut_published_composition',mode)['eval']['per_hop']; group=[d[str(i)] for i in range(13,20)];n=sum(z['n'] for z in group);v=[100*sum(z['correct_counts'][t] for z in group)/n for t in range(32)]
    ax[2].plot(range(1,33),v,label=label,color=colors[mode],lw=2)
ax[2].set_title('Published UT, 13–19 hops (n=140)');ax[2].set_xlabel('Recurrent loops');ax[2].set_ylabel('Exact answer (%)');ax[2].set_ylim(-2,103);ax[2].legend(loc='upper left',fontsize=8);ax[2].grid(alpha=.2)
fig.suptitle('Noise can accelerate learned execution while harming deeper composition',fontsize=15,fontweight='bold')
fig.savefig(ROOT/'published_curves.png',dpi=160)
