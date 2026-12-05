"""Independent pure Python BFS over physical layouts, not weighted-list quotient."""
import itertools as it,collections as co,json,time

def check(m):
    n=m+2
    E=[(i,i+1)for i in range(m-1)]+[(0,m),(0,m+1)]
    es=set(E);a,b=0,m
    x=tuple(list(range(m-3,0,-1))+[m,m+1,0,m-2,m-1])
    assert len(x)==n and set(x)==set(range(n))
    P=list(it.permutations(range(n)))
    def neigh(p):
      for i,j in E:
       q=list(p);q[i],q[j]=q[j],q[i];yield tuple(q),(i,j)
    # Direct edge-preservation automorphism test, no assumed target orbit.
    d={p:0 for p in P if all(tuple(sorted((p[i],p[j])))in es for i,j in E)}
    aut_initial=list(d);q=co.deque(d);order=list(d)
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
    # Independent DP also computes earliest distance to any first adjacency on a geodesic,
    # regardless of anticipation.
    J={};R={};choice={}
    for p in order:
     if gd(p)==1:J[p]=R[p]=0;continue
     moves=[(v,e)for v,e in neigh(p)if d[v]==d[p]-1]
     j,v,e=min((J[v]+(gd(v)>=gd(p)),v,e)for v,e in moves)
     R[p]=1+min(R[v]for v,e in moves)
     J[p]=j;choice[p]=(v,e)
    p=x;seq=[]
    while gd(p)>1:
     v,e=choice[p];seq.append(dict(swap=e,pair_before=gd(p),pair_after=gd(v),orbit_before=d[p],orbit_after=d[v]));p=v
    expected_d=m*(m+1)//2-1
    expected_j=m*(m-1)//2
    assert J[x]==expected_j and d[x]==expected_d
    assert R[x]==d[x] and d[p]==0
    return dict(stem=m,n=n,layouts=len(P),edges=E,automorphisms=aut_initial,layout=x,pair=[a,b],minimum_nonreducing=J[x],orbit_distance=d[x],earliest_first_adjacency=R[x],prefix=seq)

if __name__=='__main__':
 out=[]
 for m in range(3,8):
  t=time.monotonic();r=check(m);r['seconds']=time.monotonic()-t;out.append(r);print(m,r['orbit_distance'],r['minimum_nonreducing'],r['earliest_first_adjacency'],r['seconds'],flush=True)
  with open('broom_verified.json','w')as f:json.dump(out,f,indent=2)
