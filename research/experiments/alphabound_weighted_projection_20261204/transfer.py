import json,gzip,time,math,itertools as it
from pathlib import Path
import numpy as np
from scipy.optimize import milp,Bounds,LinearConstraint,linprog
from scipy.sparse import coo_matrix
from temporal import graph,find_cycles,matrix
from run import OLD
from check_temporal import independently_check_graph,check_cycles
def solve_witness(k,es):
 m=len(es);rr=[];cc=[];vv=[];bb=[]
 for j,(u,v,s,*_) in enumerate(es):
  for a,b,c in ([(1,-1,0),(-1,1,0)] if s==0 else [(1,1,1),(-1,-1,-1)]):
   i=len(bb);rr += [i,i,i];cc += [u,v,k+j];vv += [a,b,-1];bb.append(c)
 A=coo_matrix((vv,(rr,cc)),shape=(len(bb),k+m)).tocsc()
 upper=np.ones(k+m);upper[0]=0
 res=milp(np.array([0]*k+[1]*m),integrality=np.array([1]*k+[0]*m),
          bounds=Bounds(np.zeros(k+m),upper),constraints=LinearConstraint(A,-np.inf,np.array(bb)),
          options={'time_limit':30})
 if res.x is None:return None,None
 x=np.rint(res.x[:k]).astype(int);assert np.max(abs(x-res.x[:k]))<1e-5
 return x.tolist(),int(sum((x[u]^x[v])!=s for u,v,s,*_ in es))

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

def main():
 rows=json.load(gzip.open(OLD/'meeting.json.gz'))
 exact={r['name']:r['free']['swaps'] for r in json.load(gzip.open(OLD/'routes.json.gz'))['rows'] if 'free' in r}
 for name in ('dnn_n8','hhl_n7','sat_n7','ising_n10'):
  q=json.load(open(OLD/('astar-'+name+'.json')))[0];assert q['exact'];exact[name]=q['best']
 out=[]
 for r in rows:
  if r['name'].startswith('adder_') or 'h4' not in r or r['width']>10:continue
  t=time.perf_counter();name=r['name'];n=r['width'];g=r['interactions'];nodes,edges=graph(n,g)
  if not edges:
   x=[0];cost=0;lower=0;den=1000000;cert=[]
  else:
   x,cost=solve_witness(len(nodes),edges)
   m=len(edges);w=np.zeros(m);cycles=[];seen=set();cert=[];lower=0;den=1000000
   for step in range(20):
    new,_,_=find_cycles(nodes,edges,w)
    new=sorted(new-seen);seen.update(new);cycles+=new
    if not new:break
    A=matrix(cycles,m)
    opt=linprog(np.ones(m),A_ub=-A,b_ub=-np.ones(len(cycles)),bounds=(0,None),method='highs',options={'time_limit':30})
    if not opt.success:break
    w=opt.x;q=np.floor(np.maximum(-opt.ineqlin.marginals,0)*1e6+1e-5).astype('int64')
    den0=max(1000000,int((A.T@q).max()));p=int(q.sum());lo=(p+den0-1)//den0
    if lo>=lower:
      cert=[dict(edges=c,weight=int(v)) for c,v in zip(cycles,q) if v];lower=lo;den=den0
    if lower==cost:break
  if cert:
   d=dict(nodes=nodes,edges=[list(e[:3])+[list(e[3])]+list(e[4:]) for e in edges],certificate=cert,den=den,log=[dict(lower=lower)])
   independently_check_graph(n,g,d);assert check_cycles(d)[0]==lower
  route=None;events=None
  if x is not None:route,events=decoder(n,g,nodes,x)
  known=exact.get(name)
  if known is not None and route is not None:assert lower<=known<=route
  rec=dict(name=name,n=n,gates=len(g),cert_lower=lower,relaxation_witness=cost,route=route,old_upper=r['h4']['cost'],exact=known,seconds=time.perf_counter()-t,assignment=x,events=events,certificate=cert,den=den)
  out.append(rec);Path('transfer.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
  print(name,lower,cost,route,known,round(rec['seconds'],3),flush=True)
if __name__=='__main__':main()
