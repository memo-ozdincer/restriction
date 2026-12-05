"""Exact signed-graph reductions for feasible assignments, independent original-edge certificates."""
import argparse,collections,itertools as it,json,math,os,time,subprocess
from pathlib import Path
import numpy as np
from scipy.optimize import milp,Bounds,LinearConstraint,linprog
from scipy.sparse import coo_matrix,csr_matrix
HERE=Path(__file__).resolve().parent

def graph(n,g):
 gs=[x for x,_ in it.groupby(tuple(sorted(x)) for x in g)]
 previous={};edges=[];nodes=[(-1,-1)]
 for ti,(a,b) in enumerate(gs):
  for c in range(n):
   if c==a or c==b:continue
   v=len(nodes);nodes.append((ti,c))
   for op in (a,b):
    p=tuple(sorted((op,c)));sign=int(op>c)
    u,oldsign,prev_t=previous.get(p,(0,0,-1))
    edges.append((u,v,oldsign^sign,p,prev_t,ti))
    previous[p]=(v,sign,ti)
 return nodes,edges

def reduce_graph(n,all_edges):
 """Signed weighted Ising graph. Remove leaves/series nodes, collapse opposite parallel edges."""
 adj=[{} for _ in range(n)];steps=[];fixed=0;queue=collections.deque();active=np.ones(n,dtype=bool)
 def add(u,v,s,w):
  nonlocal fixed
  if u==v:
   if s:fixed+=w
   return
  old=adj[u].get(v)
  if old is not None:
   t,vw=old
   if t==s:w+=vw
   else:
    fixed+=min(w,vw)
    if w==vw:
      del adj[u][v];del adj[v][u];return
    if w<vw:s=t
    w=abs(w-vw)
  adj[u][v]=(s,w);adj[v][u]=(s,w)
 for u,v,s,*_ in all_edges:add(u,v,s,1)
 for u in range(1,n):
  if len(adj[u])<=2:queue.append(u)
 while queue:
  v=queue.popleft()
  if not active[v] or len(adj[v])>2 or v==0:continue
  a=sorted(adj[v].items())
  active[v]=False
  if not a:
   steps.append((v,-1,0));continue
  for u,_ in a:del adj[u][v]
  adj[v].clear()
  if len(a)==1:
   u,(s,w)=a[0];steps.append((v,u,s))
  else:
   u,(s,w)=a[0];z,(t,f)=a[1]
   # always satisfy the heavier incident edge
   if w>=f:steps.append((v,u,s))
   else:steps.append((v,z,t))
   add(u,z,s^t,min(w,f))
  for u,_ in a:
   if u!=0 and active[u] and len(adj[u])<=2:queue.append(u)
 idx=np.flatnonzero(active).tolist();ids={v:i for i,v in enumerate(idx)}
 reduced=[(ids[u],ids[v],s,w) for u in idx for v,(s,w) in adj[u].items() if u<v]
 return idx,reduced,steps,fixed

def solve_witness(n,edges,seconds):
 t=time.perf_counter();idx,es,steps,base=reduce_graph(n,edges)
 k=len(idx);m=len(es)
 if m==0:
  xr=[0]*k;status=0;gap=0.;dual=0.
 else:
  rr=[];cc=[];vv=[];bb=[]
  for j,(u,v,s,_) in enumerate(es):
   for a,b,c in ([(1,-1,0),(-1,1,0)] if s==0 else [(1,1,1),(-1,-1,-1)]):
    i=len(bb);rr += [i,i,i];cc += [u,v,k+j];vv += [a,b,-1];bb.append(c)
  A=coo_matrix((vv,(rr,cc)),shape=(len(bb),k+m)).tocsc()
  upper=np.ones(k+m);upper[0]=0
  res=milp(np.array([0]*k+[w for u,v,s,w in es]),integrality=np.array([1]*k+[0]*m),
          bounds=Bounds(np.zeros(k+m),upper),constraints=LinearConstraint(A,-np.inf,np.array(bb)),
          options={'time_limit':seconds,'mip_rel_gap':0.0,'threads':1})
  status=int(res.status);gap=getattr(res,'mip_gap',None);dual=getattr(res,'mip_dual_bound',None)
  if res.x is None:xr=[0]*k
  else:xr=np.rint(res.x[:k]).astype(int).tolist()
  assert xr[0]==0
 x=[0]*n
 for v,a in zip(idx,xr):x[v]=a
 for v,u,s in reversed(steps):x[v]=(x[u]^s) if u!=-1 else 0
 cost=int(sum((x[u]^x[v])!=s for u,v,s,*_ in edges))
 reduced_cost=base+sum(w for u,v,s,w in es if (xr[u]^xr[v])!=s)
 assert cost==reduced_cost,(cost,reduced_cost)
 return x,dict(original_nodes=n,original_edges=len(edges),reduced_nodes=k,reduced_edges=m,constant=base,cost=cost,mip_status=status,mip_gap=gap,mip_dual_est=(base+dual if dual is not None else None),seconds=time.perf_counter()-t)

def decoder(n,g,nodes,x):
 nodes={tuple(pair):i for i,pair in enumerate(nodes)}
 layout=list(range(n));events=[]
 for t,((a,b),group) in enumerate(it.groupby(g,key=lambda x:tuple(sorted(x)))):
  left=[u for u in layout if u not in (a,b) and x[nodes[t,u]]==1]
  right=[u for u in layout if u not in (a,b) and x[nodes[t,u]]==0]
  target=left+[u for u in layout if u in (a,b)]+right
  for i,u in enumerate(target):
   j=layout.index(u)
   while j>i:
    layout[j-1],layout[j]=layout[j],layout[j-1];events.append(j-1);j-=1
  assert abs(layout.index(a)-layout.index(b))==1
  for _ in group:events.append('gate')
 layout=list(range(n));i=0;cost=0
 for m in events:
  if m=='gate':
   a,b=g[i];assert abs(layout.index(a)-layout.index(b))==1;i+=1
  else:layout[m],layout[m+1]=layout[m+1],layout[m];cost+=1
 assert i==len(g)
 return cost,events

def check_cert(n,edges,certificate,den):
 usage=collections.Counter();num=0
 for cy,w in certificate:
  assert w>0
  deg=collections.Counter();p=0
  for i in cy:
   a,b,s,*_=edges[i];deg[a]+=1;deg[b]+=1;p^=s;usage[i]+=w
  assert p==1 and all(v%2==0 for v in deg.values())
  num+=w
 assert max(usage.values(),default=0)<=den
 return (num+den-1)//den,num

def greedy_pack(nodes,edges,x,path,budget):
 # C++ BFS uses original satisfied edges only, one cycle per unsatisfied edge.
 data=f'{len(nodes)} {len(edges)} {budget}\n'+' '.join(map(str,x))+'\n'+'\n'.join(f'{a} {b} {s}' for a,b,s,*_ in edges)+'\n'
 p=subprocess.run([str(path)],input=data,text=True,capture_output=True,check=True)
 lines=p.stdout.splitlines();assert lines[0].startswith('UNSAT ')
 c=[]
 for line in lines[1:]:
  words=list(map(int,line.split()));assert words[0]==len(words)-1;c.append(tuple(sorted(words[1:])))
 return c,p.stderr

def optimize_cycles(nodes,edges,x,first,budget,exe):
 # cycles selected by greedy first; if not exact, improve using weighted shortest path per unsat edge
 cycles=sorted(set(first));m=len(edges);best=[];bestval=0;log=[];start=time.perf_counter()
 target=sum((x[u]^x[v])!=s for u,v,s,*_ in edges)
 if len(cycles)==target:
  return [(c,1) for c in cycles],1,[dict(round=0,method='edge_disjoint',bound=target)],0
 if not cycles:
  dual=np.zeros(m)
 else:dual=np.zeros(m)
 for round in range(8):
  if time.perf_counter()-start>budget:break
  if cycles:
   rr=np.repeat(np.arange(len(cycles)),list(map(len,cycles)))
   cc=np.concatenate([np.array(c,dtype=np.int64) for c in cycles])
   A=csr_matrix((np.ones(len(rr),dtype='int64'),(rr,cc)),shape=(len(cycles),m))
   lp=linprog(np.ones(m),A_ub=-A,b_ub=-np.ones(len(cycles)),bounds=(0,None),method='highs',options={'time_limit':20,'threads':1})
   if not lp.success:break
   w=np.floor(np.maximum(-lp.ineqlin.marginals,0)*1e6+1e-5).astype('int64')
   den=max(1000000,int((A.T@w).max()));val=(int(w.sum())+den-1)//den
   if val>=bestval:bestval=val;best=[(c,int(v)) for c,v in zip(cycles,w) if v];bestden=den
   dual=lp.x
  else:val=0;den=1
  log.append(dict(round=round,cycles=len(cycles),bound=val,seconds=time.perf_counter()-start))
  if val==target:break
  # C++ directed separation with dual distances, only cycles with one unsat edge.
  data=f'{len(nodes)} {m} {max(1,int(budget-(time.perf_counter()-start)))}\n'+' '.join(map(str,x))+'\n'+'\n'.join(f'{u} {v} {s} {q:.12g}' for (u,v,s,*_),q in zip(edges,dual))+'\n'
  p=subprocess.run([str(exe),'--separate'],input=data,text=True,capture_output=True,check=True)
  new=[]
  for line in p.stdout.splitlines()[1:]:
   a=list(map(int,line.split()));assert a[0]+1==len(a);new.append(tuple(sorted(a[1:])))
  new=sorted(set(new)-set(cycles));log[-1]['new']=len(new)
  if not new:break
  cycles+=new
 return best,bestden if best else 1,log,time.perf_counter()-start

def main():
 p=argparse.ArgumentParser();p.add_argument('name');p.add_argument('--solve-seconds',type=int,default=60);p.add_argument('--cert-seconds',type=int,default=60);p.add_argument('--out',default='out');a=p.parse_args()
 row=next(r for r in json.load(open(HERE/'inputs.json')) if r['name']==a.name)
 if 'error'in row:print(row['error']);return
 n=row['n'];g=row['interactions'];nodes,edges=graph(n,g);t=time.perf_counter()
 print(a.name,'graph',len(nodes),len(edges),flush=True)
 x,info=solve_witness(len(nodes),edges,a.solve_seconds);print('assignment',info,flush=True)
 route,events=decoder(n,g,nodes,x);print('decoder',route,flush=True)
 out=Path(a.out);out.mkdir(exist_ok=True);path=out/(a.name+'.json')
 result=dict(name=a.name,n=n,gates=len(g),graph_nodes=nodes,graph_edges=edges,assignment=x,solver=info,route=route,events=events,root_max_distance=max([abs(u-v)-1 for u,v in g]+[0]))
 path.write_text(json.dumps(result,separators=(',',':'))+'\n')
 start=time.perf_counter()
 first,err=greedy_pack(nodes,edges,x,HERE/'cycle_pack',max(1,min(10,a.cert_seconds//4)))
 print('greedy',len(first),err,flush=True)
 # First may be union of several *packs* not a single disjoint certificate: C++ returns best disjoint pack.
 lb,_=check_cert(len(nodes),edges,[(c,1) for c in first],1)
 best,den,log,elapsed=optimize_cycles(nodes,edges,x,first,max(1,a.cert_seconds-int(time.perf_counter()-start)),HERE/'cycle_pack')
 lower,num=check_cert(len(nodes),edges,best,den)
 if lower<lb:best=[(c,1) for c in first];den=1;lower,num=check_cert(len(nodes),edges,best,den)
 assert lower<=info['cost']<=route
 result.update(certificate=best,den=den,numerator=num,lower=lower,certificate_seconds=time.perf_counter()-start,greedy_lower=lb,cert_log=log,exact=lower==route,total_seconds=time.perf_counter()-t)
 path.write_text(json.dumps(result,separators=(',',':'))+'\n')
 print('RESULT',a.name,lower,info['cost'],route,result['exact'],result['total_seconds'],flush=True)
if __name__=='__main__':main()
