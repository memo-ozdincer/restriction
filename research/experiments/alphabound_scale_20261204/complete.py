import json,sys,time,itertools as it,collections
from pathlib import Path
import numpy as np
from scipy.optimize import milp,Bounds,LinearConstraint
from scipy.sparse import coo_matrix
from scale import graph
HERE=Path(__file__).resolve().parent
def main():
 rpath=Path(sys.argv[1]);r=json.load(open(rpath));row=next(q for q in json.load(open(HERE/'inputs.json')) if q['name']==r['name'])
 n=r['n'];g=row['interactions'];x=r['assignment'];nodes,edges=graph(n,g)
 T=max(t for t,c in nodes)+1;p=list(it.combinations(range(n),2));pid={q:i for i,q in enumerate(p)};P=len(p)
 obs=collections.defaultdict(list)
 # each temporal edge's destination node corresponds to orientation for given pair at end; recover using adjacency gate.
 gs=[q for q,_ in it.groupby(tuple(sorted(q)) for q in g)]
 for t,(a,b) in enumerate(gs):
  for c in range(n):
   if c in (a,b):continue
   v=1+t*(n-2)+sum(1 for d in range(c) if d not in (a,b))
   assert nodes[v]==(t,c)
   for op in (a,b):obs[pid[tuple(sorted((op,c)))]].append((t,x[v]^int(op>c)))
 fixed=np.zeros((T,P),dtype=np.int8);var=np.full((T,P),-1,dtype=np.int64)
 init=[];constraints=[]
 for j in range(P):
  prev=-1;val=0
  for t,bit in obs[j]:
   fixed[t,j]=bit
   if val==bit:fixed[prev+1:t,j]=val
   else:
    # intermediate variables flip monotonically towards bit
    prior=-1
    for s in range(prev+1,t):
     k=len(init);init.append(val);var[s,j]=k
     if prior>=0:constraints.append(([(prior,1 if bit==1 else -1),(k,-1 if bit==1 else 1)],0))
     prior=k
   prev=t;val=bit
  fixed[prev+1:,j]=val
 tri=np.array([(pid[a,b],pid[b,c],pid[a,c]) for a,b,c in it.combinations(range(n),3)],dtype=np.int64)
 q=np.array(init,dtype=np.int8);log=[];seen=set();start=time.perf_counter();verdict='timeout'
 print('variables',len(q),'monotone constraints',len(constraints),flush=True)
 route=None;events=None
 for step in range(10):
  full=fixed.copy();mask=var>=0;full[mask]=q[var[mask]]
  signs=[1,1,-1];tval=full[:,tri[:,0]]+full[:,tri[:,1]]-full[:,tri[:,2]]
  violations=[(int(t),int(i),1) for t,i in np.argwhere(tval>1)]
  violations += [(int(t),int(i),-1) for t,i in np.argwhere(tval<0)]
  if not violations:
   layout=list(range(n));events=[];cost=0
   for t,((a,b),group) in enumerate(it.groupby(g,key=lambda x:tuple(sorted(x)))):
    position=np.zeros(n,dtype=int)
    for k,(u,v) in enumerate(p):position[u]+=full[t,k];position[v]+=1-full[t,k]
    assert sorted(position)==list(range(n))
    target=np.argsort(position).tolist();assert abs(target.index(a)-target.index(b))==1
    for i,u in enumerate(target):
     j=layout.index(u)
     while j>i:layout[j-1],layout[j]=layout[j],layout[j-1];events.append(j-1);j-=1;cost+=1
    for _ in group:events.append('gate')
   assert cost==r['solver']['cost']
   # independent route replay
   layout=list(range(n));i=0
   for s in events:
    if s=='gate':a,b=g[i];assert abs(layout.index(a)-layout.index(b))==1;i+=1
    else:layout[s],layout[s+1]=layout[s+1],layout[s]
   assert i==len(g);verdict='completed';route=cost;break
  bad=None;new=0
  for t,i,sign in violations:
   if (t,i,sign) in seen:continue
   seen.add((t,i,sign));rhs=(sign+1)//2;term=[]
   for j,s in zip(tri[i],signs):
    coeff=sign*s;k=var[t,j]
    if k<0:rhs-=coeff*fixed[t,j]
    else:term.append((int(k),coeff))
   if not term and rhs<0:bad=dict(t=t,triangle=int(i),pairids=tri[i].tolist(),orientations=full[t,tri[i]].tolist());break
   if term:constraints.append((term,int(rhs)));new+=1
  stats=dict(step=step,violations=len(violations),new=new,constraints=len(constraints),seconds=time.perf_counter()-start);log.append(stats);print(stats,flush=True)
  if bad:verdict='fixed-triangle-obstruction';log[-1]['bad']=bad;break
  if not new:verdict='stalled';break
  remaining=60-(time.perf_counter()-start)
  if remaining<=0:break
  rr=[];cc=[];vv=[];bb=[]
  for i,(terms,rhs) in enumerate(constraints):
   for k,c in terms:rr.append(i);cc.append(k);vv.append(c)
   bb.append(rhs)
  A=coo_matrix((vv,(rr,cc)),shape=(len(bb),len(q))).tocsc()
  res=milp(np.zeros(len(q)),integrality=np.ones(len(q)),bounds=Bounds(0,1),constraints=LinearConstraint(A,-np.inf,np.array(bb)),options={'time_limit':remaining,'threads':1})
  if res.x is None:verdict=f'milp_status_{res.status}';break
  q=np.rint(res.x).astype(np.int8)
 out=dict(name=r['name'],verdict=verdict,route=route,events=events,variables=len(q),log=log,seconds=time.perf_counter()-start)
 (HERE/('completion-'+r['name']+'.json')).write_text(json.dumps(out,indent=1)+'\n')
 print({k:v for k,v in out.items() if k!='events'},flush=True)
if __name__=='__main__':main()
