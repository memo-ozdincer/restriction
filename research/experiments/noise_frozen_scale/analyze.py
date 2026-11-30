import collections,json
from pathlib import Path
import numpy as np
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parent
md=['# Frozen NAND scale and semantics','','Eight policies (four paired initialization seeds), trained only on <=15-node NAND trees. No retraining; inference noise disabled. Every circuit independently verified against reference arithmetic or graph oracle. Each row shares the same small fixed input bank across policies. Greedy whole-output accuracy and independent categorical sampling probability are distinct.','',
'| Circuit | Width | Topology | Rewrite | Gates | Depth | Outputs | Irrelevant nodes | Ordinary exact | Noise exact | Noise expected |','|---|---:|---|---|---:|---:|---:|---:|---:|---:|---:|']
summary={}
for sub in ('results','supplement/results'):
 g=collections.defaultdict(list)
 for f in (R/sub).glob('*.json'):
  r=json.loads(f.read_text());g[r['spec'],r['mode']].append(r)
 for i in sorted({k[0] for k in g}):
  a,b=g[i,'fixed'],g[i,'noise30'];z=b[0];m=z['meta'];summary[sub,i]=(a,b)
  md.append(f'| {z["kind"]} | {z["width"]} | {z["style"]} | {z["transform"]} | {m["gates"]:,} | {m["depth"]} | {m["outputs"]} | {m["irrelevant"]:,} | {sum(r["greedy_word"] for r in a)}/{sum(r["n"] for r in a)} | {sum(r["greedy_word"] for r in b)}/{sum(r["n"] for r in b)} | {100*np.mean([r["expected_word"] for r in b]):.3f}% |')
md+=['','## Limitations and conclusions','',
'All-gate DAG tests at 100,000 gates avoid a shallow output-cone loophole: every gate is scored (one unused constant input). All 16 policy/input executions in each of the two depth settings were greedy-perfect, but independently sampling every output gives only about 0.67% and 1.08% whole-vector correctness, respectively. This is a deterministic execution result, not a guarantee of arbitrary-length stochastic accuracy.',
'1024-bit prefix addition and large population count exhibit real greedy failures. In contrast, the much deeper 1024-bit ripple adder was perfect on two fresh input pairs per policy. The two-channel models also solve all tested prefix adders; see capacity study. No monotone size-only error bound is established.',
'Gate relabeling and disconnected junk give identical greedy outcomes; double negation preserves correct outputs. Random DAG size, depth, final outputs and hot-parent fanout are varied, with realized fanout, reuse and irrelevant node counts in JSON. Reconvergence is measured but not fully independently controlled from topology. Sorting is four-bit keys and a supplied bitonic sorting network. Modular arithmetic is addition modulo 2^w−1. All algorithm structures are supplied; no algorithm synthesis claim.']
(R/'RESULTS.md').write_text('\n'.join(md)+'\n')
fig,ax=plt.subplots(figsize=(12,7),layout='constrained')
sel=[('64-bit add',('results',0)),('256-bit add',('results',1)),('1024-bit prefix add',('results',2)),('1024-bit ripple add',('supplement/results',0)),('64-bit multiply',('results',7)),('2048-bit popcount',('results',11)),('64-element sort',('results',14)),('256-bit mod add',('results',17)),('100k gates, depth 10',('supplement/results',1)),('100k gates, depth 100',('supplement/results',2)),('32×32 graph closure',('supplement/results',8))]
ys=np.arange(len(sel))
for j,c,l in [(0,'#7a8595','Ordinary RL'),(1,'#087e8b','Noise RL')]:
 rates=[]
 for _,k in sel:
  rs=summary[k][j];rates.append(100*sum(r['greedy_word'] for r in rs)/sum(r['n'] for r in rs))
 ax.barh(ys+(-.18 if j==0 else .18),rates,.32,color=c,label=l)
ax.set_yticks(ys,[s[0] for s in sel]);ax.invert_yaxis();ax.set_xlim(0,105);ax.set_xlabel('Exact whole-output greedy correctness (%)');ax.set_title('Frozen tiny-tree NAND policies executing supplied large circuits');ax.legend(loc='lower right');ax.grid(axis='x',alpha=.2);ax.set_axisbelow(True);fig.savefig(R/'scale_results.png',dpi=180)
