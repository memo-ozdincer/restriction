"""Independent pure Python audit of strong local conditions for join theorem."""
import itertools as it
def ccount(p):
    seen=set();c=0
    for i in range(len(p)):
        if i in seen:continue
        c+=1
        while i not in seen:seen.add(i);i=p[i]
    return c

def strong(n,E):
    E={tuple(sorted(e)) for e in E}
    edge=lambda a,b:tuple(sorted((a,b))) in E
    P=list(it.permutations(range(n)))
    A=[p for p in P if {tuple(sorted((p[a],p[b]))) for a,b in E}==E]
    def dest(p):return [tuple(a[x] for x in p) for a in A]
    def D(p):return n-max(map(ccount,dest(p)))
    values={p:D(p) for p in P}
    def swap(p,i,j):
        q=list(p);q[i],q[j]=q[j],q[i];return tuple(q)
    dcount=0;paircount=0;witnesses=[]
    for p in P:
        d=values[p]
        if d:
            dcount+=1
            if not any(values[swap(p,i,j)]==d-1 for i,j in E):
                witnesses.append(('distance',p))
        for i,j in it.combinations(range(n),2):
            if edge(i,j) or not edge(p[i],p[j]):continue
            paircount+=1
            if not any(edge(i,k) and edge(j,k) and values[swap(p,z,k)]==d-1 for z in (i,j) for k in range(n) if k not in (i,j)):
                witnesses.append(('pair',p,i,j))
    return dict(n=n,edges=sorted(E),orbit_size=len(A),distance_checks=dcount,nonadjacent_to_adjacent_checks=paircount,witnesses=witnesses)
if __name__=='__main__':
    import json
    r=strong(5,[(i,(i+1)%5) for i in range(5)])
    print(json.dumps(r));assert not r['witnesses']
