"""Independent exact checker for all exported raw scale certificates/routes."""
import collections,hashlib,itertools as it,json,gzip
from pathlib import Path
HERE=Path(__file__).resolve().parent
def verify_graph(n,g,stored_nodes,stored_edges):
 gs=[a for a,_ in it.groupby(tuple(sorted(x)) for x in g)]
 nodes={tuple(x):i for i,x in enumerate(stored_nodes)}
 assert len(nodes)==1+(n-2)*len(gs) and nodes[-1,-1]==0
 observations=collections.defaultdict(list)
 for t,(a,b) in enumerate(gs):
  for c in range(n):
   if c in (a,b):continue
   u=nodes[t,c]
   for op in (a,b):observations[tuple(sorted((op,c)))].append((t,u,int(op>c)))
 expected=[]
 for p,obs in observations.items():
  t0,u0,s0=-1,0,0
  for t,u,s in obs:
   expected.append((u0,u,s0^s,p,t0,t));t0,u0,s0=t,u,s
 actual=[(u,v,s,tuple(p),start,end) for u,v,s,p,start,end in stored_edges]
 assert sorted(expected)==sorted(actual)
 return actual
def route(n,g,events):
 line=list(range(n));i=0;cost=0
 for x in events:
  if x=='gate':
   a,b=g[i];assert abs(line.index(a)-line.index(b))==1;i+=1
  else:
   assert 0<=x<n-1;line[x],line[x+1]=line[x+1],line[x];cost+=1
 assert i==len(g)
 return cost
def check_cert(edges,cert,den):
 load=collections.Counter();total=0
 assert den>0
 for cy,w in cert:
  assert w>0 and len(set(cy))==len(cy)
  p=0;deg=collections.Counter()
  for e in cy:
   a,b,s,*_=edges[e];deg[a]+=1;deg[b]+=1;p^=s;load[e]+=w
  assert p==1 and all(x%2==0 for x in deg.values())
  total+=w
 assert max(load.values(),default=0)<=den
 return (total+den-1)//den,total
def open_json(p):return json.load(gzip.open(p,'rt') if p.suffix=='.gz' else open(p))
def main():
 rows={r['name']:r for r in json.load(open(HERE/'inputs.json'))};out={}
 for name,row in rows.items():
  p=HERE/'source_qasm'/(name+'.qasm')
  if p.exists():assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256']
  if 'error' in row:out[name]={'rejected':row['error']};continue
  n=row['n'];g=row['interactions'];r={};out[name]=r
  base=open_json(HERE/'baseline_out'/(name+'.json'))
  for x in base['ordered_sabre']:assert route(n,g,x['events'])==x['cost']
  if 'h4' in base:assert route(n,g,base['h4']['events'])==base['h4']['cost']
  r.update(ordered_sabre=min(x['cost'] for x in base['ordered_sabre']),h4=base.get('h4',{}).get('cost'),baseline_wall=base['ordered_sabre_seconds'])
  paths=list((HERE/'remote_out'/'out').glob(name+'.json*'))
  if not paths:
   r['primary']='outer-timeout'
   gs=[a for a,_ in it.groupby(tuple(sorted(x)) for x in g)]
   nodes=[(-1,-1)]+[(t,c) for t,(a,b) in enumerate(gs) for c in range(n) if c not in (a,b)]
   idx={x:i for i,x in enumerate(nodes)};memory={};es=[]
   for t,(a,b) in enumerate(gs):
    for c in range(n):
     if c in (a,b):continue
     for op in (a,b):
      pair=tuple(sorted((op,c)));sign=int(op>c);u,old,when=memory.get(pair,(0,0,-1));v=idx[t,c]
      es.append((u,v,old^sign,pair,when,t));memory[pair]=(v,sign,t)
   edges=verify_graph(n,g,nodes,es)
  else:
   primary=open_json(paths[0]);edges=verify_graph(n,g,primary['graph_nodes'],primary['graph_edges'])
   x=primary['assignment'];assert x[0]==0 and set(x)<={0,1}
   cost=sum((x[u]^x[v])!=s for u,v,s,*_ in edges);assert cost==primary['solver']['cost']
   lower,num=check_cert(edges,primary['certificate'],primary['den'])
   assert lower==primary['lower'] and num==primary['numerator']
   assert route(n,g,primary['events'])==primary['route']>=cost>=lower
   r['primary']=dict(lower=lower,abstract=cost,route=primary['route'],exact=lower==primary['route'],seconds=primary['total_seconds'],mip=primary['solver']['mip_status'])
  fallback=HERE/'fallback_out'/(name+'.json')
  if fallback.exists():
   f=open_json(fallback);x=f['assignment'];a=sum((x[u]^x[v])!=s for u,v,s,*_ in edges);assert a==f['abstract']
   lower,num=check_cert(edges,f['certificate'],f['den'])
   assert lower==f['lower'] and num==f['numerator']
   assert route(n,g,f['events'])==f['decoded']>=a>=lower
   r['fallback']=dict(lower=lower,abstract=a,route=f['decoded'],seconds=f['total_seconds'])
 print(json.dumps(out,indent=2))
 (HERE/'verified.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
