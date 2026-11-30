import numpy as np
from collections import deque
import heapq

ROOT=(b'x',b'y')
INV=bytes.maketrans(b'xXyY',b'XxYy')
SIGNS=b'xXyY'
A=12

def inv(w): return w.translate(INV)[::-1]
def reduce(w):
    out=bytearray()
    for c in w:
        if out and c==INV[out[-1]]: out.pop()
        else: out.append(c)
    return bytes(out)
def action(p,a):
    r=list(p)
    if a<4:
        i,j=divmod(a,2)
        r[i]=reduce(r[i]+(inv(r[1-i]) if j else r[1-i]))
    else:
        i,j=divmod(a-4,4)
        c=bytes([SIGNS[j]])
        r[i]=reduce(c+r[i]+inv(c))
    return tuple(r)
def length(p): return len(p[0])+len(p[1])
def replay(p,seq,cap):
    # independently compute via repeated local cancellation, not stack or graph
    for a in seq:
        r=list(p)
        if a<4:
            i,j=divmod(int(a),2)
            word=r[1-i]
            if j: word=bytes(INV[c] for c in reversed(word))
            w=r[i]+word
        else:
            i,j=divmod(int(a)-4,4)
            c=SIGNS[j]
            w=bytes([c])+r[i]+bytes([INV[c]])
        while True:
            new=w
            for c in SIGNS:
                new=new.replace(bytes([c,INV[c]]),b'')
            if new==w: break
            w=new
        r[i]=w; p=tuple(r)
        assert length(p)<=cap
    return p

def graph(cap):
    states=[ROOT]; ids={ROOT:0}; rows=[]
    for p in states:
        row=[]
        for a in range(A):
            q=action(p,a)
            if length(q)>cap: row.append(-1); continue
            k=ids.get(q)
            if k is None:
                k=len(states); ids[q]=k; states.append(q)
            row.append(k)
        rows.append(row)
    t=np.array(rows,np.int32)
    # every legal transition invertible with paired action
    for a in range(A):
        good=t[:,a]>=0
        assert np.array_equal(t[t[good,a],a^1],np.arange(len(states))[good])
    return states,t,np.array([length(p) for p in states],np.int16)

def distances(t,g,allowed=None):
    d=np.full(len(t),-1,np.int16); d[g]=0
    queue=deque([g])
    while queue:
        v=queue.popleft()
        for w in t[v]:
            if w>=0 and d[w]<0 and (allowed is None or allowed[w]):
                d[w]=d[v]+1; queue.append(w)
    return d

def path(t,d,s):
    v=s; out=[]
    while d[v]>0:
        for a,w in enumerate(t[v]):
            if w>=0 and d[w]==d[v]-1:
                out.append(a); v=w; break
        else: raise ValueError(v)
    return out

def bank(states,t,lens,cap):
    rng=np.random.default_rng(4321)
    # 12 fixed moderate targets by random sample, stratified on target length.
    goals=[0]
    for n in (5,6,7):
        goals += rng.choice(np.flatnonzero(lens==n),4,replace=False).tolist()
    tasks=[]; used=set()
    degree=np.sum(t>=0,axis=1)
    for g in goals:
        d=distances(t,g)
        mm=np.full(len(t),cap+1,np.int8)
        for c in range(int(lens[g]),cap+1):
            dc=distances(t,g,lens<=c)
            mm[(dc>=0)&(mm>c)]=c
        hs=np.flatnonzero((mm>np.maximum(lens,lens[g]))&(d>=3)&(d<=16))
        # prefer largest barrier and distance, but use matched controls strictly.
        order=rng.permutation(hs); order=sorted(order,key=lambda s:(-int(mm[s]-max(lens[s],lens[g])), -int(d[s])))
        count=0
        for s in order:
            candidates=np.flatnonzero((mm<=np.maximum(lens,lens[g]))&(d==d[s])&(lens==lens[s])&(degree==degree[s]))
            candidates=[int(c) for c in candidates if c not in used and c!=s]
            if not candidates:continue
            c=int(rng.choice(candidates))
            for label,v in [('barrier',int(s)),('control',c)]:
                cert=path(t,d,v)
                assert replay(states[v],cert,cap)==states[g]
                b=int(mm[v]); bdist=distances(t,g,lens<=b)
                bp=path(t,bdist,v)
                assert replay(states[v],bp,b)==states[g]
                before=distances(t,g,lens<=b-1) if lens[g]<b else None
                if before is not None: assert before[v]<0
                tasks.append(dict(pair=len(tasks)//2,label=label,root=v,goal=g,distance=int(d[v]),minimax=b,root_length=int(lens[v]),goal_length=int(lens[g]),degree=int(degree[v]),path=cert,bottleneck_path=bp))
            used.update([int(s),c]); count+=1
            if count>=2:break
    return tasks

def multi_dist(t,goals,allowed=None):
    d=np.full(len(t),-1,np.int16); queue=deque()
    for g in goals:
        d[g]=0; queue.append(g)
    while queue:
        v=queue.popleft()
        for w in t[v]:
            if w>=0 and d[w]<0 and (allowed is None or allowed[w]):
                d[w]=d[v]+1; queue.append(w)
    return d

def canon(p):
    # generator signed swaps, relator swap/inversion only. Conjugation is a real action.
    from itertools import permutations,product
    out=[]
    for perm in permutations((b'x',b'y')):
        for a,b in product([0,1],repeat=2):
            x=inv(perm[0]) if a else perm[0]
            y=inv(perm[1]) if b else perm[1]
            tr=bytes.maketrans(b'xXyY',x+inv(x)+y+inv(y))
            rs=[]
            for w in p:
                w=w.translate(tr)
                rs.append(min(w,inv(w)))
            out.append(tuple(sorted(rs)))
    return min(out)

def make_bank(st,t,l,cap):
    assert cap==11
    rng=np.random.default_rng(21703)
    goals=np.flatnonzero(l==2)
    d=multi_dist(t,goals)
    dlow=multi_dist(t,goals,l<=10)
    deg=np.sum(t>=0,axis=1)
    hs=np.flatnonzero((l==10)&(dlow<0))
    print("barrier candidate count",len(hs), "canonical families",len(set(canon(st[s]) for s in hs)),flush=True)
    tasks=[]; used=set()
    # independently choose family roots with preference for longer distances
    hard=sorted(rng.permutation(hs),key=lambda s:-int(d[s]))
    for h in hard:
        hk=canon(st[h])
        if hk in used: continue
        cs=np.flatnonzero((l==10)&(dlow>=0)&(d==d[h])&(deg==deg[h]))
        c=next((int(v) for v in rng.permutation(cs) if canon(st[v]) not in used|{hk}),None)
        if c is None:continue
        ck=canon(st[c])
        for label,v in [('barrier',int(h)),('control',c)]:
            cert=path(t,d,v); end=replay(st[v],cert,cap)
            assert length(end)==2 and end[0].lower()!=end[1].lower()
            row=dict(pair=len(tasks)//2,label=label,root=v,distance=int(d[v]),minimax=11 if label=='barrier' else 10,root_length=10,degree=int(deg[v]),path=cert,words=[w.decode() for w in st[v]],canonical=[w.decode() for w in canon(st[v])])
            if label=='control':
                cp=path(t,dlow,v); ep=replay(st[v],cp,10)
                assert length(ep)==2 and ep[0].lower()!=ep[1].lower()
                row['no_barrier_path']=cp
            tasks.append(row)
        used.update([hk,ck])
    print("matched pairs",len(tasks)//2,flush=True)
    # canonical families split by paired group
    pair_order=rng.permutation(len(tasks)//2)
    train_pairs=set(pair_order[:max(1,round(2*len(pair_order)/3))])
    for q in tasks:q['split']='train' if q['pair'] in train_pairs else 'test'
    # moderate roots: 6 per distance, across disjoint canonical groups
    for dist in range(2,7):
        n=0
        for v in rng.permutation(np.flatnonzero((d==dist)&(l<=9))):
            k=canon(st[v])
            if k in used: continue
            cert=path(t,d,v)
            end=replay(st[v],cert,cap)
            assert length(end)==2 and end[0].lower()!=end[1].lower()
            tasks.append(dict(pair=None,label='moderate',root=int(v),distance=int(dist),root_length=int(l[v]),degree=int(deg[v]),words=[w.decode() for w in st[v]],canonical=[w.decode() for w in k],path=cert,split='train' if n<4 else 'test'))
            used.add(k);n+=1
            if n>=6:break
    return tasks,d,dlow
