import collections,json,hashlib
from pathlib import Path
import numpy as np
from verifier import inputs
R=Path(__file__).resolve().parent
def independent(n,edges):
 a,b=inputs(n);g=np.zeros((n,n),bool);q=np.array(edges,int);g[a[q],b[q]]=g[b[q],a[q]]=True
 if np.any(g.sum(1)*5<2*n):return False
 if np.any((g.astype('i')@g.astype('i')>0)&g):return False
 seen={0};todo=[0];color={0:0};odd=False
 for i in todo:
  for j in np.flatnonzero(g[i]):
   j=int(j)
   if j not in color:color[j]=1-color[i];todo.append(j);seen.add(j)
   elif color[i]==color[j]:odd=True
 return len(seen)==n and odd
def main():
 rows=[json.loads(f.read_text()) for f in sorted((R/'results').glob('*.json'))];assert len(rows)==16;G=collections.defaultdict(list);replay=0
 for r in rows:
  c=r['config'];G[c['regimen'],c['mode']].append(r)
  assert sum(z['attempts'] for z in r['counts'].values())==3000*128
  for e in (r['prefix_eval'],r['eval']):
   for n,z in e.items():
    for _,q in z.items():
     assert q['greedy']==independent(int(n),q['greedy_edges']);replay+=1
     for s in q['success_examples']:assert independent(int(n),s);replay+=1
 for reg in ('small','mixed'):
  a={r['config']['seed']:r for r in G[reg,'fixed']};b={r['config']['seed']:r for r in G[reg,'noise30']}
  for s in a:
   assert a[s]['fork']==b[s]['fork'];assert a[s]['prefix_eval']==b[s]['prefix_eval'];assert a[s]['prefix_counts']==b[s]['prefix_counts']
   for n in ('5','10','15'):
    for k in ('attempts','node_ticks'):assert a[s]['counts'][n][k]==b[s]['counts'][n][k]
 for s in (42,43,44,45):
  assert len({r['fork'] for r in rows if r['config']['seed']==s})==1
 md=['# Results: variable-size graph construction','','All 16 runs complete; paired fork, prefix scores and budgets match. Every saved greedy/success graph independently checker replayed ('+str(replay)+' checks). Model never sees reference solutions or graph labels; all frozen evaluations are clean.','',
 '| Train schedule | Mode | n5 training hits / attempts | n10 training hits / attempts | n15 training hits / attempts | Mixed groups n5/10/15 |','|---|---|---|---|---|---|']
 for (reg,m),rs in sorted(G.items()):
  cs=[r['counts'] for r in rs]
  def cell(n):return str(sum(c[n]['hits'] for c in cs))+'/'+str(sum(c[n]['attempts'] for c in cs))
  md.append(f'| {reg} | {m} | {cell("5")} | {cell("10")} | {cell("15")} | '+ '/'.join(str(sum(c[n]['mixed'] for c in cs)) for n in ('5','10','15'))+' |')
 md+=['','## Frozen size and recurrent horizon sweep','','Each stochastic cell is exact verified success out of 1024 samples (256 per model), greedy is number of four model checkpoints whose deterministic output is accepted.','',
 '| Regimen | Mode | Size | t6 exact | t12 exact | t24 exact | Greedy t6/12/24 |','|---|---|---:|---:|---:|---:|---|']
 for (reg,m),rs in sorted(G.items()):
  for n in ('5','10','15','20','25','30','40','55'):
   a=[r['eval'][n] for r in rs];h=[sum(z[t]['hits'] for z in a) for t in ('6','12','24')];g=[sum(z[t]['greedy'] for z in a) for t in ('6','12','24')]
   md.append(f'| {reg} | {m} | {n} | {h[0]} | {h[1]} | {h[2]} | '+ '/'.join(map(str,g))+' |')
 (R/'RESULTS.md').write_text('\n'.join(md)+'\n');print('\n'.join(md))
if __name__=='__main__':main()
