import collections,json
from pathlib import Path
import numpy as np
from run import structure,aggregate
from analyze import independent
R=Path(__file__).resolve().parent
def main():
 n=5;E=n*(n-1)//2;B=(np.arange(1<<E)[:,None]>>np.arange(E))&1
 good=B[[independent(n,np.flatnonzero(e)) for e in B]];assert len(good)==12
 rows=[]
 for f in sorted((R/'results').glob('*.json')):
  r=json.loads(f.read_text());w={k:np.array(v,'f') for k,v in r['weights'].items()};E={}
  for n in (5,10,15,20,25,30,40,55):
   x,i,j=structure(n);bx=x@w['obs']+w['b'];h=np.zeros((1,len(i),len(w['b'])),'f');greedy=[];exact=[];examples={}
   for t in range(1,129):
    h=np.tanh(h@w['self']+aggregate(h,i,j,n)@w['near']+bx);q=(h@w['out']+w['ob'][0])[0];p=np.exp(-np.logaddexp(0.,-q));e=np.flatnonzero(p>.5);z=int(independent(n,e));greedy.append(z)
    if z and str(t) not in examples:examples[str(t)]=e.tolist()
    if n==5:exact.append(float(np.sum(np.prod(np.where(good,p,1-p).astype('d'),1))))
    if t in (6,12,24):assert z==r['eval'][str(n)][str(t)]['greedy']
   a=[i+1 for i,z in enumerate(greedy) if z];bad=[i+1 for i,z in enumerate(greedy) if not z];E[str(n)]=dict(greedy=greedy,exact_probability=exact,success_ticks=a,first= min(a) if a else None,first_persistent=(max(bad)+1 if bad else 1) if greedy[-1] else None,relapses=sum(x and not y for x,y in zip(greedy[:-1],greedy[1:])),success_examples=examples)
  rows.append(dict(config=r['config'],eval=E))
 (R/'timing.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')
 G=collections.defaultdict(list)
 for r in rows:G[r['config']['regimen'],r['config']['mode']].append(r)
 md=['# Frozen settling diagnostics','','Exact n5 probability enumerates all 12 accepted graphs, independent of sampled-action uniforms. Greedy validity scored every tick through 128, all eight sizes. Registered 6/12/24 greedy counts rechecked.','', '| Regimen | Mode | Mean exact native probability t6 | t12 | t24 | t128 | Native persistently valid models /4 | Median first persistent tick | Models with any greedy success at larger size |','|---|---|---:|---:|---:|---:|---:|---:|---:|']
 for (reg,m),rs in sorted(G.items()):
  a=[r['eval']['5'] for r in rs];p=[np.mean([z['exact_probability'][t-1] for z in a]) for t in (6,12,24,128)];pers=[z['first_persistent'] for z in a if z['first_persistent'] is not None];larger=sum(any(r['eval'][str(n)]['first'] is not None for n in (10,15,20,25,30,40,55)) for r in rs)
  md.append(f'| {reg} | {m} | {100*p[0]:.3f}% | {100*p[1]:.3f}% | {100*p[2]:.3f}% | {100*p[3]:.3f}% | {len(pers)} | {np.median(pers) if pers else "—"} | {larger} |')
 (R/'TIMING_RESULTS.md').write_text('\n'.join(md)+'\n');print('\n'.join(md))
if __name__=='__main__':main()
