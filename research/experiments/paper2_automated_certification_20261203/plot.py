"""Paper-ready phase portrait and certification-census diagrams (fully data-derived)."""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
HERE=Path(__file__).resolve().parent;EX=HERE.parent
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'ps.fonttype':42})
def plot_portrait():
    src=json.loads((EX/'noise_nand_timing_certificate/certificate.json').read_text())
    w={k:np.array(v) for k,v in json.loads((EX/'noise_capacity_comparison/results/nand-42-noise30-h2-u0.json').read_text())['weights'].items()}
    boxes={k:np.array(v,dtype=float) for k,v in src['boxes'].items()}
    centers={k:b.mean(0) for k,b in boxes.items()}
    vals={'L0':0,'L1':1,'G00':1,'G01':1,'G11':0}
    opts={'L0':(0,[]),'L1':(1,[]),'G00':(2,['L0','L0']),'G01':(2,['L0','L1']),'G11':(2,['L1','L1'])}
    colors=['#b75840','#207f83'];fig,axs=plt.subplots(2,3,figsize=(11,7.1),constrained_layout=True)
    x=np.linspace(-1.00002,1.00002,21);xx,yy=np.meshgrid(x,x);z=np.stack((xx,yy),axis=-1)
    d=w['out'][:,1]-w['out'][:,0];b=w['ob'][1]-w['ob'][0];mask=(z@d+b)>0
    rng=np.random.default_rng(69001);starts=rng.uniform(-1,1,(7,2));starts=np.concatenate([starts,[[0,0]]],axis=0)
    for ax,(k,(tag,children)) in zip(axs.flat,opts.items()):
        near=sum([centers[o] for o in children],start=np.zeros(2));c=near@w['left']+w['obs'][tag]+w['bias']
        F=lambda q:np.tanh(q@w['self']+c)
        delta=F(z)-z;norm=np.linalg.norm(delta,axis=-1,keepdims=True);u=delta/(np.maximum(norm,.08))
        # Discrete displacement, not an ODE streamline.
        ax.contourf(xx,yy,mask.astype(int),levels=[-.5,.5,1.5],colors=['#f9eee9','#e7f3f3'],alpha=.8)
        if np.min(z@d+b)<0<np.max(z@d+b):ax.contour(xx,yy,z@d+b,levels=[0],colors=['#424242'],linestyles='--',linewidths=.9)
        ax.quiver(xx,yy,u[...,0],u[...,1],color='#789193',alpha=.48,scale=24,width=.003,headlength=4)
        for j,q in enumerate(starts):
            hist=np.array([q]+[q]*20)
            for i in range(20):hist[i+1]=F(hist[i])
            ax.plot(hist[:,0],hist[:,1],'-o',lw=.8 if j<7 else 1.5,ms=1.9,color='#293839' if j<7 else '#7650a4',alpha=.55 if j<7 else .95)
        lo,hi=boxes[k];v=vals[k]
        ax.add_patch(Rectangle(lo,*(hi-lo),edgecolor=colors[v],facecolor=colors[v],alpha=.75,linewidth=2,zorder=8))
        ax.scatter(*centers[k],s=79,facecolors='none',edgecolors=colors[v],linewidths=1.6,zorder=9)
        ax.set(xlim=(-1.05,1.05),ylim=(-1.05,1.05),aspect='equal',xlabel='$h_1$',ylabel='$h_2$',title=f"{k}: readout {v} | {'leaf' if not children else 'children '+','.join(children)}")
        ax.set_xticks([-1,0,1]);ax.set_yticks([-1,0,1])
    ax=axs.flat[-1];ax.axis('off')
    lines=['THEOREM (archived seed42)','Five rectangles; independent exact checker.','Leaf entry ≤ 15 updates.','Gate entry ≤ 5 after both children settle.','Correct logits thereafter: 15 + 5D ticks.','Min exact logit margin 0.1782.','','Curves: actual discrete dynamics,','children fixed at displayed certified centers.','Proof covers all child states in their boxes,','not only these visualized trajectories.','','Dashed: greedy readout boundary.','Purple: zero parent start.']
    ax.text(.02,.97,'\n'.join(lines),ha='left',va='top',transform=ax.transAxes,linespacing=1.5,color='#263839',fontsize=10)
    fig.suptitle('Learned 22-parameter NAND recurrence: certified regions and discrete dynamics',fontsize=14,fontweight='bold')
    fig.savefig(HERE/'figure1_phase_portrait.pdf',bbox_inches='tight');fig.savefig(HERE/'figure1_phase_portrait.png',dpi=200,bbox_inches='tight');plt.close(fig)
def census():
    rows=[json.loads(p.read_text()) for p in (HERE/'results').glob('*.json')];native={p.name:json.loads(p.read_text()) for p in (HERE/'native_zero').glob('*.json')}
    widths=[2,4,8,16,32];methods=['fixed','ce','noise30','ce_noise'];labels=['Ordinary RL','Ordinary CE','Noise RL','Noise CE'];palette=['#9d9d9d','#adb8be','#207f83','#4b946d']
    fig,axs=plt.subplots(1,2,figsize=(10.4,4.2),constrained_layout=True,sharey=True)
    for j,(m,l,c) in enumerate(zip(methods,labels,palette)):
        filled=[];zero=[];qual=[]
        for h in widths:
            a=[r for r in rows if r['kind']=='nand' and r['width']==h and r['mode']==m];assert len(a)==3
            filled.append(sum(r['proof']['proved'] for r in a));zero.append(sum(native.get('nand-'+r['panel'],{}).get('proof',{}).get('proved',False) for r in a));qual.append(sum(r['empirical_qualified'] for r in a))
        x=np.arange(5)+(j-1.5)*.19
        axs[0].bar(x,qual,width=.17,color=c,label=l)
        axs[1].bar(x,filled,width=.17,color=c,label=l)
        axs[1].bar(x,zero,bottom=filled,width=.17,color='white',edgecolor=c,hatch='////',linewidth=1.4)
    for ax,t in zip(axs,['Empirical greedy-exact qualification','Exact certificate (solid: arbitrary start; hatched: native-zero)']):
        ax.set(xticks=np.arange(5),xticklabels=widths,xlabel='Hidden width',title=t,ylim=(0,3.3),yticks=[0,1,2,3]);ax.grid(axis='y',alpha=.2)
    axs[0].set_ylabel('Archived policies (out of 3 per condition)');axs[0].legend(frameon=False,ncol=2,loc='upper left',fontsize=8)
    fig.savefig(HERE/'figure_certification_census.pdf',bbox_inches='tight');fig.savefig(HERE/'figure_certification_census.png',dpi=200,bbox_inches='tight');plt.close(fig)
if __name__=='__main__':plot_portrait();census()
