"""Complete enumeration of possible 1/2-swap repairs of three fixed local witnesses.
Only graph constraints forced by the witness and the support of an automorphism
are imposed. All other edges may be present or absent. Outside vertices not in
support are fixed by the candidate automorphism.
"""
import itertools as it
import json
def pair(a,b):return tuple(sorted((a,b)))
def swap(p,s):
    if s is None:return p
    q=list(p);a,b=s;q[a],q[b]=q[b],q[a];return tuple(q)
def expand(edges,q):
    out=set()
    for e in edges:
        while e not in out:
            out.add(e);e=pair(q[e[0]],q[e[1]])
    return out
def cyclic(E,n,k):
    return any(all(pair(v[i],v[(i+1)%k]) in E for i in range(k)) for v in it.permutations(range(n),k))
# Base vertices, physical positions and logical labels are 0..3.
# p is the initial layout. g loc is the pair's CURRENT physical positions.
cases={
 'paw':dict(E={(0,1),(0,2),(0,3),(1,2)},N={(1,3),(2,3)},p=(2,1,3,0),g=(1,3),forbid=()),
 # path a--c--d--b: 0=a,1=b,2=c,3=d; p swaps both end edges.
 'p4':dict(E={(0,2),(2,3),(1,3)},N={(0,1),(0,3),(1,2)},p=(2,3,0,1),g=(0,1),forbid=(3,)),
 # induced claw center1, leaves0,2,3; p rotates 0,1,2.
 'claw':dict(E={(0,1),(1,2),(1,3)},N={(0,2),(0,3),(2,3)},p=(1,2,0,3),g=(0,3),forbid=(3,5)),
}
def enumerate_cases(case):
    C=cases[case];res=[]
    for n in range(4,8):
        p=C['p']+tuple(range(4,n));a,b=C['g']
        for end,other in [(a,b),(b,a)]:
            for x in range(n):
                if x in (a,b):continue
                s=pair(end,x);E=C['E']|{s,pair(other,x)}
                for t in [None,*it.combinations(range(n),2)]:
                    # Include every support vertex actually used in the candidate.
                    if set(range(4))|set(s)|set(t or ())!=set(range(n)):continue
                    q=swap(swap(p,s),t)
                    ones=expand(E|({t} if t else set()),q)
                    zeros=expand(C['N'],q)
                    if ones&zeros:continue
                    if any(cyclic(ones,n,k) for k in C['forbid']):continue
                    res.append(dict(n=n,s=s,t=t,q=q,ones=sorted(ones),zeros=sorted(zeros)))
    return res
if __name__=='__main__':
    out={case:enumerate_cases(case) for case in cases}
    print(json.dumps(out,indent=2))
