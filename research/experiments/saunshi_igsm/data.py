"""Reduced symbolic i-GSM-inspired field equations; no execution graph is output."""
import hashlib
import numpy as np

P=5
V=32
Q,CONST,ADD,SUB=range(4)
ABS=V
NA=P # no literal present

def literal(v):return ABS,int(v)
def ref(v):return int(v),NA

def row(op,u,a,b=(ABS,NA)):
    return [op,u,a[0],b[0],a[1],b[1]]

def solve(x):
    """Independent symbolic interpreter: resolve references in shuffled equations."""
    x=np.asarray(x)
    assert x.ndim==2 and x.shape[1]==6 and x[0,0]==Q
    q=int(x[0,2]); eq={int(r[1]):tuple(map(int,r)) for r in x[1:]}
    assert len(eq)==len(x)-1 and q in eq
    memo={}; active=set()
    def visit(i):
        if i in memo:return memo[i]
        assert i not in active and i in eq
        active.add(i)
        op,_,a,b,ca,cb=eq[i]
        def operand(j,c):
            if j==ABS:
                assert 0<=c<P
                return c,-1,set()
            assert c==NA
            return visit(j)
        av,ad,ar=operand(a,ca)
        if op==CONST:
            assert a==ABS and b==ABS and cb==NA
            y,d,req=av,0,{i}
        else:
            bv,bd,br=operand(b,cb)
            y=(av+bv if op==ADD else av-bv)%P
            assert op in (ADD,SUB)
            d=max(ad,bd)+1;req=ar|br|{i}
        active.remove(i);memo[i]=(y,d,req)
        return memo[i]
    return visit(q)

def sample(rng,D,N):
    assert 0<=D<N<=V
    ids=rng.choice(V,size=N,replace=False)
    rows=[]; vals={}
    def addconst(u):
        c=int(rng.integers(P));rows.append(row(CONST,u,literal(c)));vals[u]=c
    def apply(u,prev,earlier):
        a=ref(prev); va=vals[prev]
        if len(earlier) and rng.random()<.35:
            b=ref(rng.choice(earlier));vb=vals[b[0]]
        else:
            vb=int(rng.integers(P));b=literal(vb)
        if rng.random()<.5:a,b=b,a;va,vb=vb,va
        op=int(rng.integers(ADD,SUB+1));rows.append(row(op,u,a,b))
        vals[u]=(va+vb if op==ADD else va-vb)%P
    addconst(ids[0])
    for i in range(1,D+1):apply(ids[i],ids[i-1],ids[:i-1])
    q=ids[D]
    # Distractors never influence target, and share the same syntax.
    start=D+1
    for i in range(start,N):
        if i==start or rng.random()<.4:addconst(ids[i])
        else:apply(ids[i],rng.choice(ids[start:i]),ids[start:i])
    x=np.asarray([row(Q,ABS,ref(q))]+[rows[i] for i in rng.permutation(N)],np.int64)
    y=int(vals[q]); yy,dd,rr=solve(x)
    assert y==yy and D==dd and len(rr)==D+1
    return x,y

def bank(rng,B,D,N):
    pairs=[sample(rng,D,N) for _ in range(B)]
    return np.stack([x for x,y in pairs]),np.asarray([y for x,y in pairs],np.int64)

def pairbank(rng,B,D,N,kind):
    out=[]
    for _ in range(B):
        for tries in range(1000):
            x,y=sample(rng,D,N);z=x.copy()
            if kind=='leaf':
                req=solve(x)[2]
                candidates=[(i,k) for i in range(1,len(x)) if x[i,1] in req for k in (4,5) if x[i,k]<P]
                i,k=candidates[int(rng.integers(len(candidates)))];z[i,k]=(z[i,k]+int(rng.integers(1,P)))%P
            elif kind=='query':
                candidates=x[1:,1][x[1:,1]!=x[0,2]];z[0,2]=rng.choice(candidates)
            else:raise ValueError(kind)
            w=solve(z)[0]
            if w!=y:
                assert np.count_nonzero(x!=z)==1
                out.append((x,y,z,w));break
        else:raise RuntimeError('could not draw changed-answer pair')
    return np.stack([p[0] for p in out]),np.array([p[1] for p in out]),np.stack([p[2] for p in out]),np.array([p[3] for p in out])

def digest(*xs):
    h=hashlib.sha256()
    for x in xs:h.update(np.asarray(x).tobytes())
    return h.hexdigest()
