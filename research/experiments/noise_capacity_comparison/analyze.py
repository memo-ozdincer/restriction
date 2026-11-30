import collections,json
from pathlib import Path
import numpy as np
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parent
G=collections.defaultdict(list)
for f in (R/'results').glob('*.json'):
 r=json.loads(f.read_text());G[r['domain'],r['width'],r['untied'],r['mode']].append(r)
M=('fixed','noise30','ce','ce_noise')
core=('nand','minimax','sets','rps','tropical')
def avg(a,k):return np.mean([r['eval'][k]['exact'] for r in a])
def fmt(a):return f'{100*avg(a,"full-3"):.1f} / {100*avg(a,"irregular-256"):.1f}'
md=['# Width, supervision and architecture comparisons','','Each entry is native six-tick expected accuracy / held-out irregular 256-leaf expected accuracy (%). Three seeds unless untied (two). Four paired objectives. Width changes compute and parameter count; the within-width intervention is matched.','', '| Domain | Width | Parameters | Ordinary RL | Noise RL | CE | Noise CE |','|---|---:|---:|---:|---:|---:|---:|']
for d in core:
 for w in (2,4,8,16,32):
  a=[G[d,w,False,m] for m in M];md.append(f'| {d} | {w} | {a[0][0]["parameters"]} | '+' | '.join(fmt(x) for x in a)+' |')
md+=['','## Minimum tested width attaining the joint criterion','','Criterion: all three seeds >=99% expected native and >=99% expected irregular-256 accuracy. This is an empirical minimum among tested widths, not a representational lower bound.','', '| Domain | Ordinary RL | Noise RL | CE | Noise CE |','|---|---|---|---|---|']
for d in core:
 row=[]
 for m in M:
  ok=[w for w in (2,4,8,16,32) if all(r['eval']['full-3']['exact']>=.99 and r['eval']['irregular-256']['exact']>=.99 for r in G[d,w,False,m])]
  row.append(f'{min(ok)} ({G[d,min(ok),False,m][0]["parameters"]} params)' if ok else 'not attained')
 md.append(f'| {d} | '+' | '.join(row)+' |')
md+=['','## Richer payoff and set/relational operations (width32)','','| Domain | Ordinary RL | Noise RL | CE | Noise CE |','|---|---:|---:|---:|---:|']
for d in ('minmax8','minmax16','setext','setext16','relation'):
 md.append(f'| {d} | '+' | '.join(fmt(G[d,32,False,m]) for m in M)+' |')
md+=['','## Untied six-layer baseline (width16, last layer repeated beyond six ticks)','','| Domain | Ordinary RL | Noise RL | CE | Noise CE |','|---|---:|---:|---:|---:|']
for d in ('nand','minimax','rps'):md.append(f'| {d} | '+' | '.join(fmt(G[d,16,True,m]) for m in M)+' |')
md+=['','## Noise-dose comparison (width16)','', '| Domain | RL | Noise .1 | Noise .3 |','|---|---:|---:|---:|']
for d in core:md.append(f'| {d} | '+' | '.join(fmt(G[d,16,False,m]) for m in ('fixed','noise10','noise30'))+' |')
md+=['','## Frozen 22-parameter NAND circuits','','| Circuit | Ordinary RL exact words | Noise RL | CE | Noise CE |','|---|---:|---:|---:|---:|']
T=collections.defaultdict(list)
for f in (R/'tiny/results').glob('*.json'):
 r=json.loads(f.read_text());T[r['kind'],r['width'],r['mode']].append(r)
for d,w in sorted({(d,w) for d,w,m in T}):
 a=[T[d,w,m] for m in M];md.append(f'| {d} {w} | '+' | '.join(f'{sum(r["greedy_word"] for r in x)}/{sum(r["n"] for r in x)}' for x in a)+' |')
md+=['','## Compute accounting','','Estimated main recurrent matrix FLOPs = 2 H² × number of recurrent matrices × (forward node-ticks + 2 × backward node-ticks). Inference uses forward node-ticks. Omits input/readout projections, elementwise operations, sampling, and task generation. This proxy is not measured hardware FLOPs.','', '| NAND width | Parameters | Mean training node-ticks (F+B) | Estimated recurrent train FLOPs | Estimated held-out inference FLOPs |','|---|---:|---:|---:|---:|']
for w in (2,4,8,16,32):
 a=G['nand',w,False,'fixed'];cost=np.mean([r['counts']['forward_node_ticks']+r['counts']['backward_node_ticks'] for r in a]);fl=np.mean([4*w*w*(r['counts']['forward_node_ticks']+2*r['counts']['backward_node_ticks']) for r in a]);inf=np.mean([4*w*w*r['eval']['irregular-256']['node_ticks'] for r in a]);md.append(f'| {w} | {a[0]["parameters"]} | {cost:,.0f} | {fl:,.0f} | {inf:,.0f} |')
md+=['','Noise benefits supervised learning as well as RL. No claim that noise is uniquely RL-specific. Untied comparison changes parameter count and requires a last-layer reuse heuristic; it is not a parameter-matched alternative recurrent architecture. New richer classes require training because the original readout is fixed. Set difference and complement are encoded as binary operator tags (complement ignores right operand); relations are independently verified as sets of ordered pairs.']
(R/'RESULTS.md').write_text('\n'.join(md)+'\n')
fig,axs=plt.subplots(2,3,figsize=(13,7.5),layout='constrained');colors=['#737c8c','#087e8b','#cd914f','#7a4eab']
for ax,d in zip(axs.flat,core):
 for m,c in zip(M,colors):
  ps=[G[d,w,False,m][0]['parameters'] for w in (2,4,8,16,32)];ys=[100*avg(G[d,w,False,m],'irregular-256') for w in (2,4,8,16,32)];ax.plot(ps,ys,'o-',label=m,color=c)
 ax.set_xscale('log');ax.set_ylim(0,105);ax.set_title(d);ax.set_xlabel('Parameters');ax.set_ylabel('Held-out accuracy (%)');ax.grid(alpha=.2)
axs.flat[-1].axis('off');h,l=axs.flat[0].get_legend_handles_labels();axs.flat[-1].legend(h,['Ordinary RL','Noise RL','Terminal CE','Noise CE'],loc='center',fontsize=13)
fig.suptitle('Width versus computational extrapolation (256 leaves; training ≤8 leaves)',fontsize=15);fig.savefig(R/'capacity_width.png',dpi=180)
