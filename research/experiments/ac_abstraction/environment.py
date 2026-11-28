"""Finite AC primitive graph; all edges are exactly reversible free-group moves."""
from collections import deque
import numpy as np

SIGNS = (1,-1,2,-2)
# right multiplication by other relator/inverse, conjugation by generator
MOVES = tuple((i,'mul',sign) for i in (0,1) for sign in (1,-1)) + tuple(
    (i,'conj',s) for i in (0,1) for s in SIGNS)
A = len(MOVES)
GOALS = tuple(((s,), (t,)) for s in SIGNS for t in SIGNS if abs(s)!=abs(t))

def reduce_word(word):
    ans = []
    for s in word:
        if ans and ans[-1] == -s: ans.pop()
        else: ans.append(s)
    return tuple(ans)

def inverse(word):
    return tuple(-s for s in word[::-1])

def step(state, a):
    i, operation, x = MOVES[a]
    r = state[i]
    if operation == 'mul':
        q = state[1-i]
        w = reduce_word(r + (q if x==1 else inverse(q)))
    elif operation == 'conj': w = reduce_word((-x,) + r + (x,))
    else: w = inverse(r)
    return (w,state[1]) if i==0 else (state[0],w)

def independent_step(state,a):
    i = 0 if a in (0,1,4,5,6,7,12) else 1
    x,y = map(list,state)
    w,z = (x,y) if i==0 else (y,x)
    if a<4:
        w += (z if a%2==0 else [-s for s in reversed(z)])
    elif a<12:
        g = SIGNS[(a-4)%4]
        w[:] = [-g] + w + [g]
    else: w[:] = [-s for s in reversed(w)]
    j=0
    while j+1<len(w):
        if w[j]+w[j+1]==0:
            del w[j:j+2]; j=max(0,j-1)
        else: j+=1
    return tuple(x),tuple(y)

def graph(cap):
    states=list(GOALS)
    ix={s:i for i,s in enumerate(states)}
    dist=[0]*len(states)
    rows=[]
    q=0
    while q<len(states):
        s=states[q]
        row=[]
        for a in range(A):
            t=step(s,a)
            if sum(map(len,t))>cap:
                row.append(q); continue
            if t not in ix:
                ix[t]=len(states);states.append(t);dist.append(dist[q]+1)
            row.append(ix[t])
        rows.append(row); q+=1
    return states,np.asarray(rows,np.int32),np.asarray(dist,np.int16)

def orbit_key(s):
    # simple relator swaps/inversions, signed generator relabeling.
    candidates=[]
    for p,q in ((1,2),(2,1)):
        for a in (-1,1):
            for b in (-1,1):
                d={1:a*p,-1:-a*p,2:b*q,-2:-b*q}
                u,v=(tuple(d[x] for x in w) for w in s)
                for uu in (u,inverse(u)):
                    for vv in (v,inverse(v)): candidates += [(uu,vv),(vv,uu)]
    return min(candidates)

def features(states,cap):
    arr=np.zeros((len(states),2,cap),np.int8)
    for i,s in enumerate(states):
        for j,w in enumerate(s):
            arr[i,j,:len(w)]=[SIGNS.index(k)+1 for k in w]
    return np.eye(5,dtype=np.float32)[arr].reshape(len(states),-1)

if __name__=='__main__':
    import time
    for cap in (6,7,8,9,10):
        t=__import__('time').monotonic()
        s,n,d=graph(cap)
        print(cap,len(s),np.bincount(d),time.monotonic()-t,flush=True)
