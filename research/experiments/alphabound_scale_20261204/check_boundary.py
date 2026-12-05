"""Independent exact shortest-path proof for the discovered strict five-wire gap."""
import collections,itertools as it,json,heapq
n=5
p=[0,3,2,1,4]
old=[(0,4),(1,2),(3,4),(0,1),(2,3),(1,4),(3,4),(0,2)]
g=[tuple(sorted((p[a],p[b]))) for a,b in old]
pairs=list(it.combinations(range(n),2));pid={p:i for i,p in enumerate(pairs)}
def q(m,a,b):
 return (m>>pid[tuple(sorted((a,b)))]&1)^(a>b)
def solve(abstract):
 start=0 if abstract else tuple(range(n))
 dist={(0,start):0};prev={};dq=collections.deque([(0,start)])
 while dq:
  i,s=dq.popleft();cost=dist[i,s]
  if i==len(g):end=(i,s);break
  a,b=g[i]
  legal=all(q(s,a,c)==q(s,b,c) for c in range(n) if c not in (a,b)) if abstract else abs(s.index(a)-s.index(b))==1
  succ=[]
  if legal:succ.append(((i+1,s),0,'gate'))
  if abstract:
   succ.extend(((i,s^(1<<k)),1,k) for k in range(len(pairs)))
  else:
   for k in range(n-1):s1=list(s);s1[k],s1[k+1]=s1[k+1],s1[k];succ.append(((i,tuple(s1)),1,k))
  for v,w,a in succ:
   nc=cost+w
   if nc<dist.get(v,10**9):
    dist[v]=nc;prev[v]=((i,s),a)
    if w:dq.append(v)
    else:dq.appendleft(v)
 path=[]
 while end in prev:end,a=prev[end];path.append(a)
 return dict(cost=cost,actions=path[::-1],states=len(dist))
a,b=solve(True),solve(False)
assert a['cost']<b['cost']
out=dict(n=n,start_identity=True,gates=g,abstract=a,physical=b,sequence_original=old,relabel=p)
open('boundary_witness.json','w').write(json.dumps(out,indent=2)+'\n')
print(out)
