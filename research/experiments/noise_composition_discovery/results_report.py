"""Generate a compact report and figure from the preserved run records."""
import collections,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parent
rows={};native={}
for name in ('noise_composition_discovery','noise_composition_extensions','noise_graph_algorithms'):
    root=R.parent/name
    if (root/'native6.json').exists():
        for z in json.loads((root/'native6.json').read_text()):native[z['domain'],z['seed'],z['mode']]=z['exact']
    for f in (root/'results').glob('*.json'):
        z=json.loads(f.read_text());rows[z['domain'],z['seed'],z['mode']]=z
def avg(d,m,k):
    return 100*np.mean([z['eval'][k]['exact'] for (domain,s,mode),z in rows.items() if d==domain and m==mode])
def nv(d,m):
    return 100*np.mean([v for (domain,s,mode),v in native.items() if d==domain and m==mode]) if (d,42,m) in native else avg(d,m,'random-8')
ds=['minimax','minmax5','sets','rps','tropical','implication','compare','functions','mixed','mod3','mul5','sum3','distance3','nearest','reach']
md=['# Broad discovery screen — results','',
    '90 training records across 15 domains, three paired seeds per domain. All 45 paired checkpoint hashes, proposal counts, training node-tick counts, evaluation tick counts and label histograms match. Both Slurm jobs completed (2981485, 2981520). All remote result checksums verified. Native six-tick evaluations were separately replayed because the original depth-3 evaluation uses eight ticks.','',
    'Expected terminal accuracy (%), averaged across three paired policies; not a population estimate. Tree held-out tasks use 128/64 samples per policy, shared across policies. Graph queries use 128 per policy.','',
    '| Domain | Native ordinary | Native noise | Held-out ordinary | Held-out noise | Gain (pp) | Held-out bank |',
    '|---|---:|---:|---:|---:|---:|---|']
for d in ds:
    k='random-32' if d in ('distance3','nearest','reach') else 'irregular-256';a,b=avg(d,'fixed',k),avg(d,'noise30',k)
    md.append(f'| {d} | {nv(d,"fixed"):.2f} | {nv(d,"noise30"):.2f} | {a:.2f} | {b:.2f} | {b-a:+.2f} | {k} |')
md+=['','## Per-seed held-out results','', '| Domain | Seed | Ordinary | Noise |','|---|---:|---:|---:|']
for d in ds:
    k='random-32' if d in ('distance3','nearest','reach') else 'irregular-256'
    for s in (42,43,44):md.append(f'| {d} | {s} | {100*rows[d,s,"fixed"]["eval"][k]["exact"]:.2f} | {100*rows[d,s,"noise30"]["eval"][k]["exact"]:.2f} |')
for f,title in [('stretch.json','Minimax frozen deep/alternating tree evaluations'),('games.json','Exact game-derived minimax trees')]:
    rr=json.loads((R/f).read_text())['results'];md+=['',f'## {title}','','| Bank | Ordinary expected | Noise expected | Ordinary greedy | Noise greedy |','|---|---:|---:|---:|---:|']
    for k in rr[0]['eval']:
        a,b=[[r['eval'][k] for r in rr if r['mode']==m] for m in ('fixed','noise30')]
        md.append(f'| {k} | {100*np.mean([z["exact"] for z in a]):.2f} | {100*np.mean([z["exact"] for z in b]):.2f} | {sum(z["greedy"] for z in a)}/{sum(z["n"] for z in a)} | {sum(z["greedy"] for z in b)}/{sum(z["n"] for z in b)} |')
md+=['','## Frozen transfer to shared-dependency programs','','| Domain | Layers | Ordinary expected | Noise expected |','|---|---:|---:|---:|']
dag=json.loads((R/'dag.json').read_text())
for d,rr in dag.items():
    for D in (16,32):
        a,b=[np.mean([r['exact'] for r in rr if r['mode']==m and r['depth']==D]) for m in ('fixed','noise30')];md.append(f'| {d} | {D} | {100*a:.2f} | {100*b:.2f} |')
md+=['','## Frozen NAND policies executing whole arithmetic circuits','','| Circuit | Gate graph nodes | Ordinary greedy whole words | Noise greedy whole words | Ordinary expected | Noise expected |','|---|---:|---:|---:|---:|---:|']
rr=json.loads((R/'circuits.json').read_text());groups=collections.defaultdict(list)
for r in rr:groups[r['kind'],r['width']].append(r)
for (d,n),rs in groups.items():
    a,b=[[r for r in rs if r['mode']==m] for m in ('fixed','noise30')]
    md.append(f'| {d} {n}-bit | {a[0]["nodes"]} | {sum(z["greedy_word"] for z in a)}/{sum(z["n"] for z in a)} | {sum(z["greedy_word"] for z in b)}/{sum(z["n"] for z in b)} | {100*np.mean([z["expected_word"] for z in a]):.3f} | {100*np.mean([z["expected_word"] for z in b]):.3f} |')
md+=['','## Interpretation and limitations','',
 'The largest new effects are three- and five-valued min/max, cyclic tournament winner, two-element set algebra, and bounded min-plus arithmetic. Unlike the other four, set algebra also improves native competence substantially. Distance modulo three on random graphs improves, but remains poor on long paths, and the other graph tasks are negative. Mixed Boolean operations and modular arithmetic mostly fail to achieve native competence; no universal effect claim. The gate and game graph structures are supplied, not discovered. Real game inputs are fully enumerated legal payoff trees, not raw boards. The circuit experiment uses hand-built NAND gate programs; it tests the ability to execute supplied programs accurately, not invent them. All noise is removed for evaluation. The architecture embodies locality and operation sharing, and the class-balanced sampling is explicitly a designed input distribution. No asymptotic proof or claim about LLM RLVR.']
(R/'RESULTS.md').write_text('\n'.join(md)+'\n')
fig,ax=plt.subplots(1,2,figsize=(13,6),layout='constrained')
sel=['minimax','minmax5','sets','rps','tropical'];labels=['Min/max (3 values)','Min/max (5 values)','Set union/intersection','Cyclic tournament','Bounded min-plus'];y=np.arange(len(sel))
for m,offset,color,label in [('fixed',-.18,'#828d9d','Ordinary RL'),('noise30',.18,'#177c83','Hidden noise')]:
    ax[0].barh(y+offset,[avg(d,m,'irregular-256') for d in sel],.32,color=color,label=label)
ax[0].set_yticks(y,labels);ax[0].invert_yaxis();ax[0].set_xlim(0,105);ax[0].set_xlabel('Expected accuracy (%)');ax[0].set_title('Unseen 256-leaf expression trees\nTrained only on ≤ 8 leaves');ax[0].legend(loc='lower right')
names=['8-bit add','32-bit add','4-bit multiply','8-bit multiply','16-bit popcount','64-bit popcount'];y=np.arange(len(groups))
for m,offset,color in [('fixed',-.18,'#828d9d'),('noise30',.18,'#177c83')]:
    ax[1].barh(y+offset,[100*sum(z['greedy_word'] for z in rs if z['mode']==m)/sum(z['n'] for z in rs if z['mode']==m) for rs in groups.values()],.32,color=color)
ax[1].set_yticks(y,names);ax[1].invert_yaxis();ax[1].set_xlim(0,105);ax[1].set_xlabel('Exact whole-word greedy accuracy (%)');ax[1].set_title('Frozen NAND evaluator on supplied circuits\nNo arithmetic-circuit training')
for a in ax:a.grid(axis='x',alpha=.2);a.set_axisbelow(True);a.spines[['top','right']].set_visible(False)
fig.savefig(R/'discovery_results.png',dpi=180)
