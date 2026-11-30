from pathlib import Path
import json
import numpy as np
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parent
rows=json.loads((R/'trace.json').read_text());a,b=rows[:2];fig,axs=plt.subplots(2,2,figsize=(12,8),layout='constrained')
for ax,r,title in [(axs[0,0],a,'Ordinary RL (22 params)'),(axs[0,1],b,'Noise RL (22 params)')]:
 s=r['small_example'];j=s['bits'].index([0,0,1]);y=np.array(s['truth'][j]);p=np.array([t['p1'][j] for t in s['trace']]).T
 q=np.where(y[:,None],p,1-p);im=ax.imshow(q,aspect='auto',vmin=0,vmax=1,cmap='RdYlGn');ax.set_title(title+' — same input (0,0,1), chosen failure');ax.set_yticks(range(9),['a=0','b=0','c=1','NAND(a,b)','NAND(a,g3)','NAND(b,g3)','XOR(a,b)','NAND(XOR,c)','Output AND']);ax.set_xticks(range(q.shape[1]),range(1,q.shape[1]+1));ax.set_xlabel('Recurrent tick')
 for i in range(q.shape[0]):
  for j in range(q.shape[1]):ax.text(j,i,str(int(p[i,j]>.5)),ha='center',va='center',fontsize=8,color='black')
fig.colorbar(im,ax=axs[0,:],label='Probability assigned to correct value')
for r,c,label in [(a,'#8b95a4','Ordinary RL'),(b,'#087e8b','Noise RL')]:
 x=[v['depth'] for v in r['not_chain']];y=[v['first_persistent_correct'] if v['first_persistent_correct'] is not None else np.nan for v in r['not_chain']];axs[1,0].plot(x,y,label=label,color=c)
axs[1,0].plot([0,64],[1,65],'k--',alpha=.5,label='Causal lower bound');axs[1,0].set_title('Single-bit counterfactual, 64 NOT gates');axs[1,0].set_xlabel('Gate depth');axs[1,0].set_ylabel('First persistently correct tick');axs[1,0].legend()
f=json.loads((R/'failure.json').read_text())
for r,c,label in [(f[0],'#bd6a40','Original 16-channel seed45'),(f[1],'#087e8b','22-parameter seed42')]:
 axs[1,1].plot([z['tick'] for z in r['rows']],[z['wrong_output_count'] for z in r['rows']],'-o',label=label,color=c)
axs[1,1].set_yscale('symlog',linthresh=1);axs[1,1].axvline(90,color='k',ls='--',alpha=.5,label='Registered horizon');axs[1,1].set_title('1,024-bit adder: wrong output bits');axs[1,1].set_xlabel('Recurrent tick');axs[1,1].set_ylabel('Wrong bits across eight inputs');axs[1,1].legend(fontsize=8)
fig.suptitle('Actual frozen network trajectories, not inferred proof traces',fontsize=14);fig.savefig(R/'trajectory_audit.png',dpi=180)
