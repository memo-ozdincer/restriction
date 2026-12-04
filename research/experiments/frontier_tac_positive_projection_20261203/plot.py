"""Plot all locked projection points from both selected-witness experiments."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=Path(__file__).resolve().parent
a=json.loads((p/'../frontier_tac_gradient_projection_20261203/results/records.json').read_text())['conditions']
b=json.loads((p/'results/records.json').read_text())['conditions']
fig,ax=plt.subplots(figsize=(10,6.3),layout='constrained')
for rows,c,label in [(a,'#2379b7','Full inherited direction'),(b,'#b02d5d','Positive historical component')]:
 r=[x for x in rows if x['name'].startswith('project_')]
 ctrl=[x for x in rows if x['name'].startswith(('randangle_','layer_shuffle_','shrink_','actual_scale_'))]
 ax.scatter([100*x['broad_q'] for x in ctrl],[100*x['rare_q'] for x in ctrl],s=12,alpha=.14,color=c)
 ax.scatter([100*x['broad_q'] for x in r],[100*x['rare_q'] for x in r],s=38,alpha=.85,color=c,label=label)
 r=sorted(r,key=lambda x:-x['broad_q']); front=[];best=-1
 for x in r:
  if x['rare_q']>best:front.append(x);best=x['rare_q']
 ax.plot([100*x['broad_q'] for x in front],[100*x['rare_q'] for x in front],color=c,alpha=.65)
for name,label,offset in [('frozen','Frozen',(6,-14)),('zero_native_11','Actual zero coast',(6,5)),('zero_mpos_11','Positive component',(6,5)),('project_k32_s1.5','Combined: 90.9987, 11.7423',(-210,10))]:
 r=next(x for x in b if x['name']==name)
 x,y=100*r['broad_q'],100*r['rare_q'];ax.scatter(x,y,s=90,marker='*',color='black',zorder=5)
 ax.annotate(label,(x,y),xytext=offset,textcoords='offset points',fontsize=9)
ax.axvline(91,color='0.35',ls='--');ax.axhline(8,color='0.35',ls='--')
ax.set(xlabel='Broad native shortest-hit probability (%)',ylabel='Rare native shortest-hit probability (%)',title='Selected TAC checkpoint: two operations partially separate rare access and retention')
ax.legend(loc='upper left');ax.grid(alpha=.2)
ax.text(.02,.02,'Faint points: registered scale, matched-angle and layer-shuffle controls.\nLines connect observed projection envelopes, not a continuous frontier.',transform=ax.transAxes,fontsize=8,color='.3')
fig.savefig(p/'projection_frontier.png',dpi=170)
