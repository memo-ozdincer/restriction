import itertools as it,collections as co,json
def check(row):
 n,mask=int(row[0]),int(row[1]);E=[p for k,p in enumerate(it.combinations(range(n),2)) if mask>>k&1];es=set(E);a,b=map(int,row[6:8]);x=tuple(map(int,row[8]));ps=list(it.permutations(range(n)))
 def neigh(p):
  for i,j in E:
   q=list(p);q[i],q[j]=q[j],q[i];yield tuple(q),(i,j)
 d={p:0 for p in ps if all(tuple(sorted((p[i],p[j]))) in es for i,j in E)};q=co.deque(d);order=list(d)
 while q:
  p=q.popleft()
  for v,_ in neigh(p):
   if v not in d:d[v]=d[p]+1;q.append(v);order.append(v)
 gp=[[n]*n for _ in range(n)]
 for i in range(n):gp[i][i]=0
 for i,j in E:gp[i][j]=gp[j][i]=1
 for k in range(n):
  for i in range(n):
   for j in range(n):gp[i][j]=min(gp[i][j],gp[i][k]+gp[k][j])
 gd=lambda p:gp[p.index(a)][p.index(b)]
 J={};choice={}
 for p in order:
  if gd(p)==1:J[p]=0;continue
  j,v,e=min((J[v]+(gd(v)>=gd(p)),v,e) for v,e in neigh(p) if d[v]==d[p]-1)
  J[p]=j;choice[p]=(v,e)
 p=x;seq=[]
 while gd(p)>1:
  v,e=choice[p];seq.append(dict(swap=e,pair_before=gd(p),pair_after=gd(v),orbit_before=d[p],orbit_after=d[v]));p=v
 assert J[x]==int(row[3]) and d[x]==int(row[5])
 return dict(name=row[2],edges=E,layout=x,pair=[a,b],minimum_nonreducing=J[x],orbit_distance=d[x],prefix=seq)
out=[check(r) for r in map(str.split,open('anticipation7.txt')) if int(r[3])==10]
open('anticipation_witnesses.json','w').write(json.dumps(out,indent=2)+'\n')
print([(r['name'],r['minimum_nonreducing'],r['orbit_distance'],len(r['prefix'])) for r in out])
