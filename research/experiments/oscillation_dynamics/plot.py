from pathlib import Path
import json,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parent
D=json.loads((root/'results.json').read_text())['policies'];L=json.loads((root/'tangent_results.json').read_text())
modes=['reset','noise6','ordinary12','replan','replan_noise','replan_interrupt']
labels=['Reset','Noise','Ordinary 12','Replan','Replan + noise','Replan + interruption']
fig,axes=plt.subplots(2,2,figsize=(10,6.5))
for ax,name,title in zip(axes[0],['ordinary12-45','replan_interrupt-45'],['Ordinary computation: settles','Replanning + interruption: sustained flips']):
    for k,y in enumerate(D[name]['banks']['99011']['example_board_probability_traces']):
        ax.plot(y,lw=.9,label=f'Board {k+1}',alpha=.8)
    ax.set(xlim=(0,192),ylim=(0,1),title=title,xlabel='Deliberation tick',ylabel='P(correct first branch)')
    ax.axhline(.5,ls='--',color='gray',lw=.7)
axes[0,0].legend(loc='upper right',fontsize=7)
x=np.arange(6); widths=.23
for j,(label,metric) in enumerate([('Strong probability flips','late_strong_flip_count'),('No recurrence ≤48 ticks','unresolved')]):
    v=[]
    for mode in modes:
        b=[b for k,vv in D.items() if k.startswith(mode+'-') for b in vv['banks'].values()]
        v.append(sum(z[metric] if metric!='unresolved' else z['period_counts']['0.001'].get('0',0) for z in b)/512*100)
    axes[1,0].bar(x+(j-.5)*widths,v,widths,label=label)
axes[1,0].set(ylim=(0,105),ylabel='% of 512 policy-board cases',xticks=x,xticklabels=labels,title='Late-time recurrent behavior')
axes[1,0].tick_params(axis='x',rotation=35,labelsize=8);axes[1,0].legend(fontsize=7)
ls=[[v for k,b in L.items() if k.startswith(mode+'-') for z in b.values() for v in z['per_board']] for mode in modes]
axes[1,1].boxplot(ls,tick_labels=labels,showfliers=False)
axes[1,1].axhline(0,ls='--',color='gray');axes[1,1].tick_params(axis='x',rotation=35,labelsize=8)
axes[1,1].set(ylabel='Finite-time log gain per tick',title='Local tangent-vector expansion')
fig.suptitle('Replanning training gives qualitatively different recurrent dynamics',fontsize=14)
fig.tight_layout();fig.savefig(root/'dynamics.png',dpi=180,bbox_inches='tight')
