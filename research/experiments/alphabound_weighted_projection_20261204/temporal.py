import json,itertools as it, time, math
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix,csc_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.optimize import linprog
from run import OLD

def graph(n,g):
  gs=[x for x,_ in it.groupby(tuple(sorted(x)) for x in g)]
  previous={};edges=[];nodes=[(-1,-1)]
  for ti,(a,b) in enumerate(gs):
    for c in range(n):
      if c==a or c==b:continue
      v=len(nodes);nodes.append((ti,c))
      for op in (a,b):
        p=tuple(sorted((op,c)))
        sign=int(op>c)
        u,oldsign,prev_t=previous.get(p,(0,0,-1))
        edges.append((u,v,oldsign^sign,p,prev_t,ti))
        previous[p]=(v,sign,ti)
  return nodes,edges

def find_cycles(nodes,edges,w,max_cycles=1000):
  # Each parity-layer node is 2*u+p. Cheapest parallel edge determines path.
  m=len(nodes); arcs={}
  for i,(u,v,s,*_) in enumerate(edges):
    for p in (0,1):
      a=2*u+p;b=2*v+(p^s)
      old=arcs.get((a,b))
      if old is None or w[i]<w[old]:
        arcs[a,b]=arcs[b,a]=i
  row,col=np.array(list(arcs)).T
  vals=np.array([w[i] for i in arcs.values()]); vals=np.maximum(vals,1e-10)
  adj=csr_matrix((vals,(row,col)),shape=(2*m,2*m))
  cycles=set()
  # Order beginning with initial order vertex, then all observation vertices;
  # process small batches to cap memory.
  examined=0;worst=1.
  for start in range(0,m,64):
    srcs=np.arange(start,min(m,start+64))*2
    dist,pre=dijkstra(adj,indices=srcs,return_predecessors=True,limit=1.)
    for j,src in enumerate(srcs):
      examined+=1
      goal=src+1
      if dist[j,goal]>=1.-1e-7:continue
      worst=min(worst,dist[j,goal])
      path=[];u=goal
      while u!=src:
        v=int(pre[j,u]);assert v>=0,(src,u)
        path.append(arcs[v,u]);u=v
      # Closed parity-inconsistent walk. If undirected edge retraced, its
      # traversal multiplicity matters. Keep odd-multiplicity edges; resulting
      # Eulerian subgraph still has parity XOR1, hence >=1 violation.
      odd=tuple(sorted(e for e in set(path) if path.count(e)%2))
      assert odd and sum(edges[i][2] for i in odd)%2==1
      cycles.add(odd)
    if len(cycles)>=max_cycles:break
  return cycles,examined,worst

def matrix(cycles,m):
  row=np.repeat(np.arange(len(cycles)),list(map(len,cycles)))
  col=np.concatenate([np.array(x) for x in cycles])
  return csr_matrix((np.ones(len(row),dtype='int64'),(row,col)),shape=(len(cycles),m))

def main():
  out=[]
  for r in json.load(open(OLD/'scale.json'))['circuits']:
    n=int(r['name'].split('n')[-1]); g=r['interactions']
    nodes,edges=graph(n,g)
    print(r['name'],'graph',len(nodes),len(edges),flush=True)
    cycles=[];seen=set();m=len(edges);w=np.zeros(m);log=[]
    for step in range(20):
      t=time.perf_counter();new,examined,worst=find_cycles(nodes,edges,w)
      new=sorted(new-seen);cycles+=new;seen.update(new)
      if not new:break
      A=matrix(cycles,m)
      opt=linprog(np.ones(m),A_ub=-A,b_ub=-np.ones(len(cycles)),bounds=(0,None),method='highs',options={'time_limit':30})
      if not opt.success:
        print('LP FAIL',opt.message,flush=True);break
      w=opt.x
      raw=-opt.ineqlin.marginals
      q=np.floor(np.maximum(raw,0)*1e6+1e-5).astype('int64')
      den=max(1000000,int((A.T@q).max()))
      num=int(q.sum());lower=(num+den-1)//den
      cert=[dict(edges=c,weight=int(w)) for c,w in zip(cycles,q) if w]
      rec=dict(step=step,cycles=len(cycles),new=len(new),examined=examined,worst=worst,raw=float(opt.fun),lower=lower,rational=f'{num}/{den}',active=len(cert),seconds=time.perf_counter()-t)
      log.append(rec);print(rec,flush=True)
      data=dict(name=r['name'],n=n,nodes=nodes,edges=edges,log=log,certificate=cert,den=den)
      (Path(__file__).parent/(r['name']+'-temporal.json')).write_text(json.dumps(data,separators=(',',':'))+'\n')
      # Terminate on an explicit checked assignment, not the solver's dual estimate.
      if Path('parity_witness.json').exists():
        witness=next(o for o in json.load(open('parity_witness.json')) if o['name']==r['name'])
        x=witness['assignment']
        if x is not None and lower==sum((x[u]^x[v])!=s for u,v,s,*_ in edges):break

    out.append(dict(name=r['name'],log=log))
  Path('temporal.json').write_text(json.dumps(out,indent=1)+'\n')
if __name__=='__main__':main()
