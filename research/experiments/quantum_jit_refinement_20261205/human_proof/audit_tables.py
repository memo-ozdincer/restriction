"""Independent finite crosscheck of human-readable 12-row orbit tables."""
import itertools as it,json
from pathlib import Path
text=Path("BASE_CASES.md").read_text()
def audit(n,cyc,part):
    def canon(p):
        if cyc:
            k=p.index(0);p=p[k:]+p[:k];r=p[:1]+p[:0:-1]
        else:r=p[::-1]
        return min(p,r)
    def distance(p,a,b):
        d=abs(p.index(a)-p.index(b));return min(d,n-d) if cyc else d
    edges=[(i,i+1) for i in range(n-1)]+([(0,n-1)] if cyc else [])
    rows={}
    for line in part.splitlines():
        if not line.startswith('|') or not line[1].isdigit():continue
        fields=line.strip('|').split('|')
        p=tuple(map(int,fields[0]));d=int(fields[1]);neighbors=list(map(int,fields[2].split(',')));w={}
        if fields[3]!='—':
            for pair in fields[3].split('; '):
                g,s=pair.split(':');w[tuple(map(int,g))]=tuple(map(int,s))
        rows[p]=(d,neighbors,w)
    assert set(rows)=={canon(p) for p in it.permutations(range(n))}
    checked=0
    for p,(d,ns,w) in rows.items():
        vals=[]
        for a,b in edges:
            q=list(p);q[a],q[b]=q[b],q[a];vals.append(rows[canon(tuple(q))][0])
        assert sorted(vals)==ns and all(abs(d-e)<=1 for e in vals)
        if d:assert d-1 in vals
        else:assert p==tuple(range(n))
        violated={g for g in edges if distance(p,*g)>1}
        assert violated==set(w)
        for g,s in w.items():
            assert distance(p,*s)==1
            q=tuple(s[1] if x==s[0] else s[0] if x==s[1] else x for x in p)
            assert rows[canon(q)][0]==d-1 and distance(q,*g)<distance(p,*g)
            checked+=1
    return dict(n=n,rows=len(rows),violated_cases=checked)
p4=text.split('### Four-vertex path')[1].split('### Five-cycle')[0]
c5=text.split('### Five-cycle')[1].split('## Every longer')[0]
out=[audit(4,False,p4),audit(5,True,c5)]
for n in (6,7):
    p=[1,3,0,2]+list(range(4,n));c=lambda a,b:min((a-b)%n,(b-a)%n)
    R=[sum(c(p[i],(i+a)%n) for i in range(n)) for a in range(n)]
    F=[sum(c(p[i],(a-i)%n) for i in range(n)) for a in range(n)]
    assert R[0]==6 and min(R[1:]+F)>6
    out.append(dict(n=n,rotations=R,reflections=F))
Path('table_audit.json').write_text(json.dumps(out,indent=2)+'\n')
print(out)
