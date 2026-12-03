import json,collections,itertools,time
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;S=P.parent.parent/'hard_reversible_bottleneck';N=5;G=20;H=9;ROOT=(1,2,4,8,16);ACT=list(itertools.permutations(range(N),2));goal=tuple(json.loads((S/'linear_task.json').read_text())['target']);layers=[{tuple(r['state']):[(a,tuple(z)) for a,z in r['links']] for r in l} for l in json.loads((S/'linear_dag.json').read_text())];I=np.eye(1<<N,dtype=np.float32)
def prob(w,s):
 z=(I[list(s)].ravel()@w).astype(np.float64);p=np.exp(z-z.max());return p/p.sum()
def replay(seq):
 s=list(range(1<<N))
 for a in seq:
  i,j=ACT[a];s=[v^(((v>>j)&1)<<i) for v in s]
 tar=[sum(((r&x).bit_count()%2)<<i for i,r in enumerate(goal)) for x in range(1<<N)];assert s==tar

def paths():
 p=[(ROOT,())]
 for l in layers:p=[(z,w+(a,)) for s,w in p for a,z in l[s]]
 assert len(p)==2596 and all(s==goal for s,w in p)
 return [w for s,w in p]
# Adjacent gates commute exactly when source not other's destination and vice versa.
def commute(a,b):
 i,j=ACT[a];k,l=ACT[b];return i!=l and k!=j

def classes(words):
 pool=set(words);out=[]
 while pool:
  w=pool.pop();q=[w]
  for u in q:
   for i in range(H-1):
    if commute(u[i],u[i+1]):
     v=u[:i]+(u[i+1],u[i])+u[i+2:]
     if v in pool:pool.remove(v);q.append(v)
  out.append(q)
 return out

def evaluate(w,ps,groups):
 pp={s:prob(w,s) for l in layers for s in l};dp={goal:np.ones(H+1)};choices={};fixed={goal:1.};prefixes=[{ROOT:1.}]
 for l in layers:
  v=collections.defaultdict(float)
  for s,p in prefixes[-1].items():
   for a,z in l[s]:v[z]+=p*pp[s][a]
  prefixes.append(v)
 native=[]
 for l in layers[::-1]:
  for s,links in l.items():
   arr=np.zeros(H+1);arr[0]=sum(pp[s][a]*dp[z][0] for a,z in links)
   for k in range(1,H+1):
    v=sum(pp[s][a]*dp[z][k] for a,z in links);a,z=max(links,key=lambda az:dp[az[1]][k-1]);f=dp[z][k-1];arr[k]=max(f,v);choices[s,k]=('force',a,z) if f>v else ('native',None,None)
   dp[s]=arr
 for k in range(H+1):
  reachable=set(prefixes[k]);native.append(max(dp[s][0] for s in reachable))
 # highest-prob shortest paths under native
 probs=[]
 for seq in ps:
  v=ROOT;p=1.
  for t,a in enumerate(seq):
   p*=pp[v][a];v=dict(layers[t][v])[a]
  probs.append(p)
 z=sum(probs);assert np.isclose(z,dp[ROOT][0],atol=1e-50,rtol=1e-8);inds={p:i for i,p in enumerate(ps)};masses=[sum(probs[inds[v]] for v in group)/z for group in groups];best=int(np.argmax(probs));replay(ps[best]);
 # A representative adaptive k=2 trajectory: when native, follow link maximizing actual contribution to current expected success, not a probability-1 oracle.
 seq=[];trace=[];s=ROOT;k=2
 for t,l in enumerate(layers):
  if k and choices[s,k][0]=='force':_,a,v=choices[s,k];k-=1;forced=True
  else:a,v=max(l[s],key=lambda az:pp[s][az[0]]*dp[az[1]][k]);forced=False
  trace.append(dict(state=s,gate=a,p=float(pp[s][a]),forced=forced,native_best=float(dp[s][0])));seq.append(a);s=v
 replay(seq)
 return dict(native=float(z),forced=dp[ROOT].tolist(),prefix_only=native,best_path_share=float(max(probs)/z),best_path=list(ps[best]),largest_commute_class_share=max(masses),commute_effective=float(1/sum(x*x for x in masses)),adaptive2_trace=trace)
def main():
 t=time.time();ps=paths();g=classes(ps);assert all(len(q)>0 for q in g);rows=[]
 for f in sorted((S/'linear_runs').glob('*.json')):
  r=json.loads(f.read_text());w=np.array(r['weights'],np.float32);o=evaluate(w,ps,g);o.update(seed=r['seed'],mode=r['mode'],switch=r['switch']);rows.append(o);print(f.stem,'native',o['native'],'F',o['forced'][:5],'P',o['prefix_only'][:5],'best share',o['best_path_share'], 'class share',o['largest_commute_class_share'])
 (P/'synthesis_access.json').write_text(json.dumps(dict(paths=len(ps),classes=len(g),classes_sizes=sorted(map(len,g),reverse=True),rows=rows,wall=time.time()-t),indent=2))
if __name__=='__main__':main()
