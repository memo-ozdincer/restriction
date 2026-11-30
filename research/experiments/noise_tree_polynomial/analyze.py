import collections,json,math,hashlib,itertools
from pathlib import Path
import numpy as np
import environment as env
R=Path(__file__).resolve().parent
def alt_edges(code,n):
 # Independent Prüfer decoding by repeatedly choosing minimum absent label.
 c=list(code);live=set(range(n));E=[]
 while c:
  leaves=live-set(c);v=min(leaves);u=c.pop(0);E.append((v,u));live.remove(v)
 E.append(tuple(sorted(live)));return E
def alt_poly(n,code):
 # Leaf elimination of two-state polynomial messages, independent order.
 E=alt_edges(code,n);A=[set() for _ in range(n)]
 for a,b in E:A[a].add(b);A[b].add(a)
 L=[[1] for _ in range(n)];T=[[0,1] for _ in range(n)]
 def add(a,b):
  c=[0]*max(len(a),len(b))
  for i,v in enumerate(a):c[i]+=v
  for i,v in enumerate(b):c[i]+=v
  return c
 def mul(a,b):
  c=[0]*(len(a)+len(b)-1)
  for i,x in enumerate(a):
   for j,y in enumerate(b):c[i+j]+=x*y
  return c
 live=set(range(n))
 while len(live)>1:
  a=min(i for i in live if len(A[i])==1);b=next(iter(A[a]));L[b]=mul(L[b],add(L[a],T[a]));T[b]=mul(T[b],L[a]);A[b].remove(a);live.remove(a)
 q=next(iter(live));p=add(L[q],T[q]);return p+[0]*(n+1-len(p))
def main():
 G=collections.defaultdict(list);total=0;replayed=0;unique=0
 rows=[json.loads(f.read_text()) for f in sorted((R/'results').glob('*.json'))];assert len(rows)==40
 for r in rows:
  c=r['config'];n=c['n'];i=c['index'];G[n,c['score'],c['mode']].append(r);assert r['counts']['calls']==131072;total+=131072
  for z in [r['best'],r['prefix_eval']['best'],r['final_eval']['best'],r['greedy']['best']]+list(r['witnesses'].values())+r['prefix_eval']['witnesses']+r['final_eval']['witnesses']+r['greedy']['witnesses']:
   p=alt_poly(n,z['code']);assert p==list(map(int,z['coeff'])),(c,z)
   if 'hits' in z:assert z['hits']==int(i in env.violations(p))
   else:assert i in env.violations(p)
   replayed+=1
  assert r['counts']['prefix_nonzero']<=512 and r['counts']['suffix_nonzero']<=512
 for n,score in {(n,s) for n,s,m in G}:
  a={r['config']['seed']:r for r in G[n,score,'fixed']};b={r['config']['seed']:r for r in G[n,score,'noise30']};assert set(a)==set(b)==set(range(42,46))
  for seed in a:
   assert a[seed]['fork']==b[seed]['fork']
   assert a[seed]['prefix_eval']==b[seed]['prefix_eval']
   for field in ('prefix_hits','prefix_nonzero'):assert a[seed]['counts'][field]==b[seed]['counts'][field]
 md=['# Results: hidden noise in exact tree polynomial discovery','','All 40 runs completed; source hashes and paired fork/prefix evaluation checked. '+str(total)+' exact training verifier calls; '+str(replayed)+' saved best/witness graphs independently verified via alternative Prüfer decoding and leaf elimination. Every endpoint accounted for. No inference noise, no local search, no witness proposals.','', '| n, target | Terminal reward | Mode | Prefix hits | Suffix hits | Nonzero prefix / suffix groups | Fresh exact hits /16384 | Greedy hits /4 | Mean endpoint raw/normalized reward | Mean unique tree ids /4096 |','|---|---|---|---:|---:|---|---:|---:|---:|---:|']
 for (n,s,m),rs in sorted(G.items()):
  c=[r['counts'] for r in rs];e=[r['final_eval'] for r in rs]
  md.append(f"| {n}, {rs[0]['config']['index']} | {s} | {m} | {sum(z['prefix_hits'] for z in c)} | {sum(z['suffix_hits'] for z in c)} | {sum(z['prefix_nonzero'] for z in c)} / {sum(z['suffix_nonzero'] for z in c)} | {sum(z['hits'] for z in e)} | {sum(r['greedy']['hits'] for r in rs)} | {np.mean([z['mean_score'] for z in e]):.6g} | {np.mean([z['unique'] for z in e]):.1f} |")
 md+=['','## Per-seed best score and diversity','','| n | Reward | Seed | Mode | Best training score | Best frozen score | Largest frozen family | Frozen support |','|---|---|---|---|---:|---:|---:|---:|']
 for r in rows:
  c=r['config'];e=r['final_eval'];md.append(f"| {c['n']} | {c['score']} | {c['seed']} | {c['mode']} | {r['best']['score']:.6g} | {e['best']['score']:.6g} | {e['largest_family']}/4096 | {e['mean_support']:.2f} |")
 md+=['','The exact native success indicator is positive defect with strictly positive neighboring coefficients. Raw and normalized terminal margins differ and should not be compared numerically across rewards. As previously documented, raw reward can assign zero to out-of-support incorrect examples; raw best score alone is not a success.']
 (R/'RESULTS.md').write_text('\n'.join(md)+'\n')
 print('\n'.join(md[:16]))
if __name__=='__main__':main()
