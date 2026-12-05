"""Fixed-width residual synthesis on signed prefix reversals."""
from itertools import product
import json
import math
import time
import numpy as np

ranges=((1,2,3,4),(-2,-1,0,1),(0,1,2),(1,2,3,4),(0,1,2),(0,1,2,3,4))
grammar=list(product(*ranges))
classic=np.array([3,-1,1,3,1,0])
def features(p):
    def parts(s):
        good=[b-a==1 for a,b in zip(s,s[1:])]
        deep=sum(good[j] and not good[j-1] for j in range(1,len(good)))
        tip=(s[0]==-1 and s[1]!=-2) or any(
            (a,b) in ((1,2),(-2,-1)) for a,b in zip(s,s[1:]))
        return np.array([sum(good),deep,int(tip),s[-1]==len(s),s[-2:]==(len(s)-1,len(s))])
    gap=sum(b-a!=1 for a,b in zip(p,(*p[1:],len(p)+1)))
    return np.r_[parts(p)-parts(tuple(-x for x in p)), -gap]

def lc(p):
    # Alternating components of two perfect matchings on signed extremities.
    expanded=[0]
    for x in p:
        endpoints=(2*abs(x)-1,2*abs(x))
        expanded.extend(endpoints if x>0 else reversed(endpoints))
    expanded.append(2*len(p)+1)
    black=[0]*len(expanded)
    for a,b in zip(expanded[::2],expanded[1::2]):
        black[a],black[b]=b,a
    seen=set()
    cycles=0
    for i in range(len(black)):
        if i in seen:continue
        cycles+=1
        j=i
        while j not in seen:
            seen.update((j,black[j]))
            j=black[j]^1
    trivial=sum(black[i]==(i^1) for i in range(0,len(black),2))
    return len(p)+1+cycles-2*trivial-2*(p[0]!=1)

def dataset(n):
    identity=tuple(range(1,n+1))
    states=[identity]; ids={identity:0}; depth=[0]; edges=[]
    for i,p in enumerate(states):
        adj=[]
        for j in range(1,n+1):
            v=tuple(-x for x in p[:j][::-1])+p[j:]
            if v not in ids:
                ids[v]=len(states);states.append(v);depth.append(depth[i]+1)
            adj.append(ids[v])
        edges.append(adj)
    assert len(states)==math.factorial(n)*2**n
    edges=np.array(edges);dist=np.array(depth)
    vals=np.stack([features(p) for p in states])
    vals=vals[0]-vals
    diff=np.unique((vals[:,None,:]-vals[edges]).reshape(-1,6),axis=0)
    assert np.max(diff@classic)<=4
    base=np.maximum.reduce([vals[:,5],(vals@classic+3)//4,np.array([lc(p) for p in states])])
    strong=1+base[edges].min(axis=1);strong[0]=0;strong=np.maximum(strong,base)
    assert np.all(strong<=dist)
    return vals,diff,dist,base,strong

def evaluate(w,data):
    vals,diff,dist,base,strong=data
    drops=diff@w
    if max(drops)>4:
        return None,diff[np.argmax(drops)]
    h=np.maximum(0,(vals@w+3)//4)
    assert np.all(h<=dist)
    return (int(((h==dist)&(base<dist)).sum()),int(np.maximum(h-base,0).sum()),
            int(((h==dist)&(strong<dist)).sum())),None

def search(method,data,limit):
    start=time.monotonic()
    rng=np.random.default_rng(5505)
    available=list(grammar)
    known=[]
    elites=[]
    records=[]
    best=(-1,-1,-1)
    winner=None
    rejected=0
    while available and len(records)<limit:
        if method=='cegis' and known:
            available=[w for w in available if all(sum(a*b for a,b in zip(w,v))<=4 for v in known)]
            if not available:break
        if method in ('lex','cegis','ceiling'):
            i=0
        elif not elites or rng.random()<0.2:
            i=int(rng.integers(len(available)))
        elif method=='evolution':
            parent=elites[int(rng.integers(len(elites)))][1]
            distance=np.count_nonzero(np.asarray(available)!=parent,axis=1)
            i=int(rng.choice(np.flatnonzero(distance==distance.min())))
        else:
            # Fit independent categorical probabilities to the best observed proposals.
            pop=np.array([v for _,v in elites])
            weights=np.ones(len(available))
            aa=np.array(available)
            for j,domain in enumerate(ranges):
                counts=np.array([1+sum(pop[:,j]==v) for v in domain])
                weights*=counts[aa[:,j]-domain[0]]
            i=int(rng.choice(len(available),p=weights/weights.sum()))
        w=available.pop(i)
        score,cut=evaluate(w,data)
        if cut is not None:
            known.append(tuple(map(int,cut)))
            rejected+=1
        else:
            if score>best:best,winner=score,w
            elites=sorted(elites+[(score,w)],reverse=True)[:8]
        records.append([w,score])
    return dict(method=method,seconds=time.monotonic()-start,scored=len(records),rejected=rejected,
                winner=winner,score=best,trace=records)

if __name__=='__main__':
    train=dataset(5)
    runs=[search(m,train,len(grammar) if m=='ceiling' else 96)
          for m in ['lex','cegis','evolution','elite_distribution','ceiling']]
    test=dataset(6)
    for r in runs:
        if r['winner']:
            score,cut=evaluate(r['winner'],test)
            r.update(transfer=score,counterexample=None if cut is None else cut.tolist())
    print(json.dumps(dict(features=['adjacency','deep block','one','bottom','bottom two','gap'],
                         runs=runs,widths=[dict(states=len(d),signatures=len(sig),base_exact=int(sum(b==d)),
                         lookahead_exact=int(sum(s==d))) for _,sig,d,b,s in (train,test)])))
