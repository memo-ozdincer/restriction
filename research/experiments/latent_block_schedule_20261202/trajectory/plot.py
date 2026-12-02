import json,tarfile
from pathlib import Path
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
with tarfile.open(P/'results.tar.gz') as f:
 ds=[json.load(f.extractfile(f'results/pointer/{s}-rl.json')) for s in (42,43,44)]
fig,ax=plt.subplots(1,3,figsize=(12,3.3),sharey=True,layout='constrained')
for a,d in zip(ax,ds):
 e=d['eval'];t=list(range(0,601,50));v=[e[f't{i}']['16-15-long']['correct']/512*100 for i in t];mean=e['mean12']['16-15-long']['correct']/512*100
 a.plot(t,v,'o-',color='#426cbd',lw=2,ms=4,label='Captured policy');a.axhline(mean,color='#18824d',lw=2,ls='--',label='12-checkpoint mean');a.set_title(f'Seed {d["seed"]}');a.set_xlabel('Ordinary RL updates');a.grid(alpha=.22);a.set_ylim(0,100)
ax[0].set_ylabel('15-hop exact accuracy (%)');ax[0].legend(loc='upper left',fontsize=8);fig.suptitle('Averaged weights outperform every captured RL checkpoint on fresh 15-hop tasks',fontweight='bold');fig.savefig(P/'trajectory_curves.png',dpi=170)
