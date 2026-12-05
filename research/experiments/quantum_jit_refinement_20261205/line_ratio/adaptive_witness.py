import numpy as np,itertools as it,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'quantum_routing_graphs_20261205'))
from replay import solve

def run(n,C=2):
 ps=list(it.permutations(range(n)));idx={p:i for i,p in enumerate(ps)};N=len(ps)
 dst=np.zeros((N,n-1,n-1),dtype=np.int32);valid=np.zeros((N,n-1,n-1),dtype=bool);cost=np.zeros((N,n-1),dtype=np.int16);ref=np.zeros((N,n-1),dtype=np.int32)
 for j,p in enumerate(ps):
  for a in range(n-1):
   l,r=sorted((p.index(a),p.index(a+1)));g=r-l-1;cost[j,a]=g;z=p[l+1:r]
   for k in range(g+1):
    dst[j,a,k]=idx[p[:l]+z[:k]+(p[l],p[r])+z[k:]+p[r+1:]];valid[j,a,k]=True
   ref[j,a]=idx[tuple(a+1 if x==a else a if x==a+1 else x for x in p)]
 v=np.zeros(N,dtype=np.int32);hist=[v]
 while v[0]==0:
  z=np.where(valid,v[dst],100000).min(2)+cost;z=np.where(cost>0,z,0)
  w=np.maximum(z.max(1),np.maximum(0,v[ref].max(1)-C))
  assert not np.array_equal(w,v)
  v=w;hist.append(v)
 leaves=[]
 def tree(j,q,t,seq,oc,jc):
  if not t or hist[t][j]==0:
   leaves.append((seq,oc,jc));return
  pre=hist[t-1]
  for a in range(n-1):
   if pre[ref[j,a]]-C==hist[t][j]:
    qq=q[:a]+(q[a+1],q[a])+q[a+2:]
    tree(ref[j,a],qq,t-1,seq,oc+1,jc);return
  for a in range(n-1):
   if cost[j,a] and pre[dst[j,a][valid[j,a]]].min()+cost[j,a]==hist[t][j]:
    for v in dst[j,a][valid[j,a]]:
     tree(v,q,t-1,seq+(tuple(sorted((q[a],q[a+1]))),),oc,jc+int(cost[j,a]))
    return
  assert False
 tree(0,tuple(range(n)),len(hist)-1,(),0,0)
 edges=[(i,i+1) for i in range(n-1)];unique={seq for seq,oc,jc in leaves}
 out=[]
 for seq in sorted(unique):
  o,j=[solve(n,edges,seq,tuple(range(n)),x) for x in (False,True)]
  out.append(dict(seq=seq,opt=o,jit=j,ratio=j/max(1,o)))
 assert all(jc-C*oc>=hist[-1][0] for seq,oc,jc in leaves)
 return dict(n=n,epochs=len(hist)-1,adversarial_value=int(hist[-1][0]),leaves=len(leaves),unique=len(unique),max_fixed_ratio=max(x['ratio'] for x in out),results=out,adaptive_paths=[dict(seq=s,opt_upper=o,jit_actual=j) for s,o,j in leaves])
if __name__=='__main__':
 for n in map(int,sys.argv[1:]):print(json.dumps(run(n)),flush=True)
