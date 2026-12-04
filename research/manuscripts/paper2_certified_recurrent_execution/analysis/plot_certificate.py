"""Faithful plot of archived weights; arrows are conditional discrete updates, not a single ODE."""
import hashlib,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
P=Path(__file__).resolve().parent
E=P.parents[2]/'experiments'
C=json.load(open(E/'noise_nand_timing_certificate/certificate.json'))
Wfile=E/'noise_capacity_comparison/results/nand-42-noise30-h2-u0.json'
assert hashlib.sha256(Wfile.read_bytes()).hexdigest()==C['checkpoint_sha256']
W={k:np.array(v,dtype=float) for k,v in json.load(open(Wfile))['weights'].items()}
boxes={k:np.array(v,float) for k,v in C['boxes'].items()}
cent={k:v.mean(0) for k,v in boxes.items()}
colors={0:'#c96335',1:'#196d92'}
values={'L0':0,'L1':1,'G00':1,'G01':1,'G11':0}
setup={'L0':(0,()),'L1':(1,()),'G00':(2,('L0','L0')),'G01':(2,('L0','L1')),'G11':(2,('L1','L1'))}
def F(h,tag,children):
 x=h@W['self']+W['obs'][tag]+W['bias']
 if children:x=x+sum((cent[k] for k in children),start=np.zeros(2))@W['left']
 return np.tanh(x)
def rect(ax,k):
 lo,hi=boxes[k];ax.add_patch(Rectangle(lo,*(hi-lo),facecolor=colors[values[k]],edgecolor=colors[values[k]],alpha=.65,lw=1.3))
def boundary(ax):
 a=W['out'][:,1]-W['out'][:,0];b=W['ob'][1]-W['ob'][0];x=np.linspace(-1.08,1.08,100)
 if abs(a[1])>1e-12:ax.plot(x,(-b-a[0]*x)/a[1],ls='--',lw=.8,color='#555',label='Readout boundary')
 else:ax.axvline(-b/a[0],ls='--',lw=.8,color='#555')
def axes(ax):
 ax.set(xlim=(-1.08,1.08),ylim=(-1.08,1.08),aspect='equal',xlabel='$h_1$',ylabel='$h_2$')
 ax.add_patch(Rectangle((-1.00002,-1.00002),2.00004,2.00004,fill=False,ec='#aaa',lw=.9))
fig,axs=plt.subplots(2,3,figsize=(10.7,7.0),layout='constrained')
ax=axs.flat[0];axes(ax);boundary(ax)
offset={'L0':(-.30,.08),'L1':(.06,.10),'G00':(.10,.03),'G01':(.1,.12),'G11':(-.32,-.15)}
for k in boxes:
 rect(ax,k);x=cent[k];o=offset[k];ax.annotate(k,x,xytext=x+o,fontsize=9,color=colors[values[k]],arrowprops=dict(arrowstyle='-',color=colors[values[k]],lw=.7))
ax.set_title('A · Five certified regions\nexact margin ≥ 0.1782')
grid=np.linspace(-1,1,13);X,Y=np.meshgrid(grid,grid);H=np.stack([X,Y],-1);rng=np.random.default_rng(42)
starts=np.vstack(([0.,0.],rng.uniform(-1,1,(6,2))))
for i,(k,(tag,children)) in enumerate(setup.items(),1):
 ax=axs.flat[i];axes(ax);boundary(ax);rect(ax,k)
 D=F(H,tag,children)-H
 ax.quiver(X,Y,D[:,:,0],D[:,:,1],color='#a0a0a0',angles='xy',scale_units='xy',scale=6,width=.003)
 for h in starts:
  row=[h]
  for _ in range(20):row.append(F(row[-1],tag,children))
  row=np.array(row);ax.plot(row[:,0],row[:,1],'.-',markersize=2,lw=.75,color=colors[values[k]],alpha=.60)
 lo,hi=boxes[k];ins=ax.inset_axes([.49,.04,.48,.40]);pad=(hi-lo)*.2
 ins.set_xlim(lo[0]-pad[0],hi[0]+pad[0]);ins.set_ylim(lo[1]-pad[1],hi[1]+pad[1]);rect(ins,k)
 for r in C['rows']:
  if r['tag']==k and 'entry_image' in r:
   l,u=np.array(r['entry_image']);ins.add_patch(Rectangle(l,*(u-l),edgecolor='#111',fill=False,lw=.6,alpha=.6))
 ins.set_xticks([]);ins.set_yticks([]);ins.set_title('entry enclosures',fontsize=7)
 ax.set_title(f'{chr(65+i)} · {k}, bit {values[k]}\n≤{C["entry_ticks"][k]} ticks after inputs settle')
fig.suptitle('Certified learned NAND dynamics | 22 parameters',fontsize=15)
fig.savefig(P/'certified_regions.pdf');fig.savefig(P/'certified_regions.png',dpi=200)
(P/'figure_metadata.json').write_text(json.dumps(dict(checkpoint=C['checkpoint_sha256'],source_certificate=hashlib.sha256((E/'noise_nand_timing_certificate/certificate.json').read_bytes()).hexdigest(),trajectory_seed=42,conditional_children={k:list(v[1]) for k,v in setup.items()},scope='Arrows show F(h)-h with fixed child centers, empirical trajectories noise-free; inset entry enclosures from rigorous certificate for all predecessor boxes, not trajectory data.'),indent=2)+'\n')
