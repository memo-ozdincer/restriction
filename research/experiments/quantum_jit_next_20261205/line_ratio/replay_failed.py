import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'quantum_routing_graphs_20261205'))
from replay import solve
out=[]
for src in ('antichain6.jsonl','normalized_profiles.jsonl'):
 for r in map(json.loads,open(src)):
  if r.get('status')=='failed-certificate' and not r.get('anchored') and 'trace' in r:out.append((r['n'],r['trace'],src))
a=open('antichain6-D2.txt').read().splitlines();assert a[0].startswith('FAIL')
out.append((6,list(map(int,a[1].split())),'antichain6-D2.txt'))
for n,trace,src in out:
 q=list(range(n));g=[];ref=0
 for x in trace:
  if x>=128:a=x-128;q[a],q[a+1]=q[a+1],q[a];ref+=1
  else:g.append(tuple(sorted((q[x],q[x+1]))))
 edge=[(i,i+1)for i in range(n-1)]
 o,j=[solve(n,edge,g,tuple(range(n)),k)for k in (False,True)]
 print(json.dumps(dict(source=src,n=n,trace=trace,seq=g,ref_upper=ref,opt=o,jit=j,ratio=j/max(o,1))))
