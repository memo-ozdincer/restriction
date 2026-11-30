from pathlib import Path
import json,sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'internal_replan_followup'))
import base
prev=json.loads((here.parent/'oscillation_critique/results.json').read_text())
data=here.parent/'internal_computation_followup/results/internal_replan_followup/results'
modes=['reset','noise6','ordinary12','replan','replan_noise','replan_interrupt']
labels=['Ordinary 6','Hidden noise','Ordinary 12','Replan','Replan + noise','Replan + erase']
colors=['#8b97a5','#6d8294','#435369','#0b8b8b','#8959a7','#c45d30']
boards=base.bank(290003,4,2,4,6)
nb,mask,x=base.pack(boards);rr=np.arange(len(boards));pos=np.array([b.root for b in boards]);ca=np.array([[p[0] for p in b.options[b.root]] for b in boards]);truth=np.array([base.true_next(b,b.root) for b in boards])
def trace(name):
 d=json.loads((data/f'{name}.json').read_text());P={k:np.array(v,'f') for k,v in d['weights'].items()}
 pr,h,cache,*_=base.forward(P,nb,mask,x,pos,ca,np.full(len(boards),120),120,np.random.default_rng(0),cache=True)
 H=np.stack([rec[2] for rec in cache[0]])
 logits=H[:,rr[:,None],ca]@P['out']
 margin=logits[:,rr,truth]-logits[:,rr,1-truth]
 return 1/(1+np.exp(-margin.astype('d')))
p=trace('replan_interrupt-45');q=trace('ordinary12-45')
fig,ax=plt.subplots(2,2,figsize=(10,7))
for i,a in enumerate(ax.flat):
 a.plot(np.arange(1,121),q[:,i],label='Ordinary 12',color=colors[2],lw=1.8)
 a.plot(np.arange(1,121),p[:,i],label='Replan + erasure',color=colors[-1],lw=1.5)
 a.axvline(12,color='#999999',ls='--',lw=1)
 a.axhline(.5,color='#b8b8b8',ls=':',lw=1)
 a.set(title=f'Fresh board {i+1}',ylim=(-.03,1.03),xlim=(1,120))
 a.spines[['top','right']].set_visible(False);a.grid(axis='y',alpha=.14)
for a in ax[:,0]:a.set_ylabel('P(correct first branch)')
for a in ax[1,:]:a.set_xlabel('Recurrent ticks (fixed observation)')
fig.suptitle('One policy repeatedly changes its decision while thinking',fontsize=15,fontweight='bold')
h,l=ax[0,0].get_legend_handles_labels();fig.legend(h,l,loc='upper center',ncol=2,bbox_to_anchor=(.5,.94),frameon=False)
fig.text(.5,.015,'First four boards of independently generated bank 290003; no board selection. Dashed line = 12-tick training budget.',ha='center',fontsize=9)
fig.tight_layout(rect=[0,.035,1,.89]);fig.savefig(here/'individual_oscillation.png',dpi=180,bbox_inches='tight')
fig,ax=plt.subplots(figsize=(8.6,4.4))
for i,(mode,label,color) in enumerate(zip(modes,labels,colors)):
 vals=[np.mean([prev[f'{mode}-{s}'][str(b)]['tail_switch_fraction'] for b in (290003,390003)])*100 for s in range(42,46)]
 ax.bar(i,np.mean(vals),color=color,width=.63,alpha=.8)
 ax.scatter(np.full(4,i)+np.linspace(-.12,.12,4),vals,color='#182638',s=28,zorder=3)
 ax.text(i,max(np.mean(vals)+3,3),f'{np.mean(vals):.1f}%',ha='center',fontsize=9)
ax.set_xticks(range(6),labels,rotation=18,ha='right');ax.set_ylim(0,110);ax.set_ylabel('Boards with ≥3 confident alternations (%)');ax.spines[['top','right']].set_visible(False);ax.grid(axis='y',alpha=.15)
ax.set_title('Persistent decision switching is specific to replanning-trained policies',loc='left',fontweight='bold',fontsize=12)
fig.text(.5,.01,'Ticks 61–120, two fresh 64-board banks per seed; points = four training seeds per arm.',ha='center',fontsize=8)
fig.tight_layout(rect=[0,.04,1,1]);fig.savefig(here/'oscillation_prevalence.png',dpi=180,bbox_inches='tight')
