"""Independent 0-1 shortest path over actual gates and layouts."""
import json,itertools as it,heapq
def solve(n,edges,seq,layout,jit,commute=False):
    gp=[[0 if i==j else n for j in range(n)] for i in range(n)]
    for a,b in edges:gp[a][b]=gp[b][a]=1
    for k in range(n):
        for i in range(n):
            for j in range(n):gp[i][j]=min(gp[i][j],gp[i][k]+gp[k][j])
    pre=[sum(1<<j for j in range(i) if not commute or set(seq[i])&set(seq[j])) for i in range(len(seq))]
    todo=[(0,0,tuple(layout))]; best={}
    def distance(p,i):a,b=seq[i];return gp[p.index(a)][p.index(b)]
    while todo:
        c,mask,p=heapq.heappop(todo)
        if (mask,p) in best:continue
        best[mask,p]=c
        if mask==(1<<len(seq))-1:return c
        ready=[i for i,r in enumerate(pre) if not mask>>i&1 and mask&r==r]
        for i in ready:
            if distance(p,i)==1:heapq.heappush(todo,(c,mask|1<<i,p))
        for a,b in edges:
            q=list(p);q[a],q[b]=q[b],q[a];q=tuple(q)
            if not jit or any(distance(q,i)<distance(p,i) for i in ready):heapq.heappush(todo,(c+1,mask,q))
if __name__=='__main__':
    out=[]
    for r in map(json.loads,open('graphs.jsonl')):
        if r['status']!='counterexample':continue
        args=[r[k] for k in ('n','edges','sequence','layout')]
        ordered=[solve(*args,j) for j in (False,True)]
        assert ordered==[r['optimal'],r['jit']]
        out.append(dict(**r,independent=ordered,commuting=[solve(*args,j,True) for j in (False,True)]))
    with open('replay.json','w') as f:json.dump(out,f,indent=2)
    print(len(out),'verified',sum(r['commuting'][0]<r['commuting'][1] for r in out),'survive disjoint commutation')
