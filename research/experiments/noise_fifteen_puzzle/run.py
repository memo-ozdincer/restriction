import argparse, copy, hashlib, json, time
from pathlib import Path
import numpy as np
import base
base.H=base.W=4
H=W=4; N=16; ACTIONS=4; DIRS=base.DIRS; GOAL=np.array(base.goal(H,W)); IDX,VALID=base.grid(H,W)
DIST=np.abs(np.arange(N)[:,None]//W-np.arange(N)[None,:]//W)+np.abs(np.arange(N)[:,None]%W-np.arange(N)[None,:]%W)
def manhattan(s):
    a=np.array(s);p=np.arange(N);return int(DIST[p[a>0],a[a>0]-1].sum())
def scramble(rng,n):
    s=tuple(map(int,GOAL)); prev=-1
    for _ in range(n):
        z=s.index(0);legal=np.flatnonzero(VALID[z]);legal=legal[legal!=(prev^1)] if prev>=0 else legal
        a=int(rng.choice(legal));s=base.move_tuple(s,a,H,W);prev=a
    return s
def ida_cap(s,limit):
    board=list(s);count=0;zero=board.index(0)
    def hm(z,i):
        t=board[i];return int(DIST[i,t-1]) if t else 0
    def dfs(z,g,h,t,prev):
        nonlocal count
        f=g+h
        if f>t:return f
        if h==0:return -1
        if count>=limit:return -2
        count+=1;nxt=10**9
        for a in np.flatnonzero(VALID[z]):
            a=int(a)
            if prev>=0 and a==(prev^1):continue
            j=int(IDX[z,a]);h2=h-hm(z,j)+int(DIST[z,board[j]-1]);board[z],board[j]=board[j],board[z]
            r=dfs(j,g+1,h2,t,a);board[z],board[j]=board[j],board[z]
            if r<0:return r
            nxt=min(nxt,r)
        return nxt
    thresh=manhattan(s)
    while count<limit:
        r=dfs(zero,0,manhattan(s),thresh,-1)
        if r==-1:return dict(solved=True,distance=thresh,expanded=count)
        if r==-2:break
        thresh=r
    return dict(solved=False,lower_bound=manhattan(s),expanded=count)
def build_bank():
    solved=tuple(map(int,GOAL));allstates={solved};frontier=[solved];pools=[];rng=np.random.default_rng(804122)
    for d in range(1,9):
        new=set()
        for s in frontier:
            for a in np.flatnonzero(VALID[s.index(0)]):
                z=base.move_tuple(s,int(a),H,W)
                if z not in allstates:new.add(z)
        frontier=sorted(new);allstates.update(frontier);idx=rng.permutation(len(frontier));k=max(1,min(8,len(frontier)//3))
        # Leave at least one training root per depth.
        pools.append(dict(depth=d,train=[frontier[i] for i in idx[k:]],test=[frontier[i] for i in idx[:k]]))
    mid=[];hard=[];seen=set(allstates);count=0
    while len(mid)<24:
        n=int(rng.integers(20,33));s=scramble(rng,n)
        if s in seen or manhattan(s)<10:continue
        seen.add(s);mid.append(dict(state=s,scramble=n,manhattan=manhattan(s),ida=ida_cap(s,10000)))
    while len(hard)<24:
        count+=1
        n=int(rng.integers(48,81));s=scramble(rng,n)
        if s in seen or manhattan(s)<22:continue
        q=ida_cap(s,10000)
        if q['solved']:continue
        seen.add(s);hard.append(dict(state=s,scramble=n,manhattan=manhattan(s),ida=q))
    return dict(pools=pools,medium=mid,hard=hard,hard_scramble_draws=count)
def visible(s):return base.features(s,H,W)
def action_step(s,a):
    z=s.argmin(1);assert VALID[z,a].all();j=IDX[z,a];i=np.arange(len(s));out=s.copy();out[i,z]=s[i,j];out[i,j]=0;return out
def trainbatch(w,roots,mode,arng,nrng):
    roots=np.repeat(roots,8,axis=0);s=roots.copy();B=len(s);done=np.all(s==GOAL,1);records=[];seq=[]
    for _ in range(16):
        eps=nrng.standard_normal((6,B,N,len(w['bias'])),dtype='f');p,_,ca=base.forward(w,visible(s),s.argmin(1),IDX,VALID,6,.3*eps if mode=='noise30' else None,True);a=base.sample_actions(p,arng.random(B));records.append((p,a,~done,ca));seq.append(a);s=np.where(done[:,None],GOAL,action_step(s,a));done|=np.all(s==GOAL,1)
    for root,actions,win in zip(roots,np.stack(seq,axis=1),done):
        x=tuple(root)
        for a in actions:
            if x==tuple(map(int,GOAL)):break
            x=base.move_tuple(x,int(a),H,W)
        assert (x==tuple(map(int,GOAL)))==win
    score=done.reshape(-1,8).astype('f');adv=(score-score.mean(1,keepdims=True)).ravel();g={k:np.zeros_like(v) for k,v in w.items()};active=0
    for p,a,act,ca in records:
        dl=p.copy();dl[np.arange(B),a]-=1;dl*=adv[:,None]*act[:,None]/B
        part=base.backward(w,ca,dl)
        for k in g:g[k]+=part[k]
        active+=int(act.sum())
    return g,dict(episodes=B,wins=int(done.sum()),mixed=int(((score.sum(1)>0)&(score.sum(1)<8)).sum()),active_actions=active,padded_actions=B*16,node_ticks=B*16*6*N*2)
def evaluate(w,bank,seed,ticks,kind,mode='model',replicas=64):
    rows=np.array([s for p in bank['pools'] for s in p['test']]) if kind=='shallow' else np.array([q['state'] for q in bank[kind]])
    horizon={'shallow':16,'medium':48,'hard':80}[kind];rng=np.random.default_rng(seed);record=[]
    for root in rows:
        s=np.repeat(root[None],replicas,axis=0);done=np.zeros(replicas,bool);seq=[];active=0
        for _ in range(horizon):
            z=s.argmin(1);legal=VALID[z];active+=int((~done).sum())
            if mode=='model':p,_,_=base.forward(w,visible(s),z,IDX,VALID,ticks)
            elif mode=='random':p=legal/legal.sum(1,keepdims=True)
            else:
                # At most four native candidate actions per state. No lookahead or solver distance.
                costs=np.full((len(s),4),10**6)
                for a in range(4):
                    ids=np.flatnonzero(legal[:,a])
                    if len(ids):
                        v=action_step(s[ids],np.full(len(ids),a));costs[ids,a]=[manhattan(t) for t in v]
                best=costs==costs.min(1,keepdims=True);p=best/best.sum(1,keepdims=True)
            a=base.sample_actions(p,rng.random(replicas));seq.append(a);s=np.where(done[:,None],GOAL,action_step(s,a));done|=np.all(s==GOAL,1)
        for actions,win in zip(np.stack(seq,axis=1),done):
            x=tuple(root)
            for a in actions:
                if x==tuple(map(int,GOAL)):break
                x=base.move_tuple(x,int(a),H,W)
            assert (x==tuple(map(int,GOAL)))==win
        record.append(dict(wins=int(done.sum()),n=replicas,active=active))
    return dict(n=sum(r['n'] for r in record),wins=sum(r['wins'] for r in record),rows=record,horizon=horizon,ticks=ticks,padded_actions=len(rows)*replicas*horizon)
def main(a):
    bank=json.loads(Path(a.bank).read_text());pools=[np.array(p['train']) for p in bank['pools']];w=base.init(np.random.default_rng(a.seed),16);m={k:np.zeros_like(v) for k,v in w.items()};v=copy.deepcopy(m);tr,ar,pr=[np.random.default_rng(a.seed+j) for j in (10000,20000,30000)];counts={k:0 for k in ('episodes','wins','mixed','active_actions','padded_actions','node_ticks')};fork=None;hist=[];t=time.time()
    for i in range(1,1201):
        roots=np.array([pool[int(tr.integers(len(pool)))] for pool in (pools[j] for j in tr.integers(8,size=8))]);g,c=trainbatch(w,roots,'fixed' if i<=600 else a.mode,ar,pr);base.update(w,m,v,g,i,.003)
        for k in counts:counts[k]+=c[k]
        if i==600:fork=base.hash_state(w,m,v);hist.append(dict(update=i,eval=evaluate(w,bank,77100,6,'shallow',replicas=16),counts=dict(counts)))
    E={f'{kind}-{ticks}':evaluate(w,bank,77100+ticks,ticks,kind) for kind in ('shallow','medium','hard') for ticks in (6,12)}
    out=dict(seed=a.seed,mode=a.mode,counts=counts,history=hist,fork=fork,eval=E,weights={k:v.tolist() for k,v in w.items()},bank_sha256=hashlib.sha256(Path(a.bank).read_bytes()).hexdigest(),seconds=time.time()-t);Path(a.out).write_text(json.dumps(out,indent=2)+'\n');print(a.seed,a.mode,{k:(v['wins'],v['n']) for k,v in E.items()},flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--seed',type=int);p.add_argument('--mode',choices=['fixed','noise30']);p.add_argument('--bank',default='bank.json');p.add_argument('--out');p.add_argument('--build-bank',action='store_true');p.add_argument('--baseline',action='store_true');a=p.parse_args()
    if a.build_bank:Path(a.bank).write_text(json.dumps(build_bank(),indent=2)+'\n')
    elif a.baseline:
        bank=json.loads(Path(a.bank).read_text());E={f'{k}-{m}':evaluate(None,bank,77106,0,k,m) for k in ('shallow','medium','hard') for m in ('random','manhattan')};Path(a.out).write_text(json.dumps(E,indent=2)+'\n')
    else:main(a)
