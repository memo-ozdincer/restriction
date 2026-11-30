import argparse,hashlib,json,time,math
from pathlib import Path
import numpy as np
import base
def masked(w,x,M,alive,T,eps=None,cache=False):
    _,ca=base.forward(w,x,M,T,eps,cache)
    h=ca[2];z=h@w['out']+w['ob'][0]
    active=alive.any(1);legal=alive.copy();legal[~active,0]=True
    z=np.where(legal,z,-np.inf);p=np.exp(z-z.max(1,keepdims=True));p/=p.sum(1,keepdims=True)
    return p,ca,active
def obs_graph(A,x,alive):
    A2=A*alive[:,:,None]*alive[:,None,:];degree=A2.sum(2)
    y=x.copy();y[:,:,1]=degree/3
    M=A2/np.maximum(1,degree[:,:,None])
    return y,M
def choose(A,alive,selected,a,active):
    ids=np.flatnonzero(active);vi=a[ids];assert np.all(alive[ids,vi])
    selected[ids,vi]=1
    alive[ids]&=~(A[ids,vi]>0);alive[ids,vi]=False
def train(a):
    tr,ar,pr=[np.random.default_rng(a.seed+j) for j in (10000,20000,30000)];w=base.init(np.random.default_rng(a.seed));m={k:np.zeros_like(z) for k,z in w.items()};v={k:np.zeros_like(z) for k,z in w.items()};dig=lambda:hashlib.sha256(b''.join(z.tobytes() for z in (w,m,v) for z in z.values())).hexdigest()
    cnt=dict(attempts=0,reward_sum=0.,mixed=0,node_ticks=0,decisions=0);hash_=hashlib.sha256();fork=None;hist=[];start=time.time()
    for t in range(1,1201):
        n=int(tr.choice((8,12,16,20)));x,A,_,G=base.make_train(tr,n,12,8);B=len(x);hash_.update(x.tobytes());hash_.update(A.tobytes())
        alive=np.ones((B,n),bool);selected=np.zeros((B,n),'f');caches=[]
        for step in range(n//2):
            y,M=obs_graph(A,x,alive);eps=.3*pr.standard_normal((3,B,n,16),dtype='f')
            p,ca,active=masked(w,y,M,alive,3,eps if a.mode=='noise30' and t>600 else None,True)
            action=(ar.random(B)[:,None]>np.cumsum(p,1)).sum(1)
            # Guard against tiny FP deficit of the last cumulative bin.
            action=np.minimum(action,n-1);bad=~alive[np.arange(B),action]&active
            if bad.any():action[bad]=np.where(alive[bad],np.arange(n),-1).max(1)
            dl=p.copy();dl[np.arange(B),action]-=1;dl*=active[:,None]
            caches.append((ca,dl));cnt['decisions']+=int(active.sum())
            choose(A,alive,selected,action,active)
        assert not alive.any()
        r=selected.mean(1);ref=[]
        for j,(_,e) in enumerate(G):
            q,valid,_=base.verify(selected[8*j:8*j+8],e,'mis');assert valid.all();ref.extend(q)
        assert np.array_equal(r,np.array(ref,'f'))
        z=r.reshape(-1,8);adv=(z-z.mean(1,keepdims=True)).ravel();g={k:np.zeros_like(w[k]) for k in w}
        for ca,dl in caches:
            gg=base.backward(w,ca,dl*adv[:,None]/B)
            for k in g:g[k]+=gg[k]
        base.update(w,m,v,g,t)
        cnt['attempts']+=B;cnt['mixed']+=int((z.max(1)>z.min(1)).sum());cnt['reward_sum']+=float(r.sum());cnt['node_ticks']+=2*3*B*n*(n//2)
        if t==600:fork=dig()
        if t%300==0:hist.append(dict(update=t,counts=dict(cnt)))
    ev=evaluate(w,a.bank)
    R=dict(seed=a.seed,mode=a.mode,fork=fork,history=hist,counts=cnt,task_sha256=hash_.hexdigest(),bank_sha256=hashlib.sha256(Path(a.bank).read_bytes()).hexdigest(),weights={k:z.tolist() for k,z in w.items()},eval=ev,seconds=time.time()-start)
    Path(a.out).write_text(json.dumps(R,separators=(',',':'))+'\n')
    print(a.seed,a.mode,round(R['seconds'],2),[(k,round(np.mean([x['score']['3-greedy']['mean'] for x in v]),4)) for k,v in ev.items()],flush=True)
def evaluate(w,bank):
    bank=base.bank_load(bank,'mis');out={}
    for key,items in bank.items():
        rows=[]
        for A,e,x,u,ref in items:
            n=len(A);B=len(x);AA=np.broadcast_to(A,(B,n,n));row={}
            # Sparse aggregation for eval: gather original neighbor indices,
            # multiply by current alive mask and divide by current degree.
            nbr=[np.flatnonzero(A[i]) for i in range(n)];K=max(1,max(map(len,nbr)))
            ix=np.zeros((n,K),int);mask=np.zeros((n,K),'f')
            for j,ns in enumerate(nbr):ix[j,:len(ns)]=ns;mask[j,:len(ns)]=1
            for T in (3,6):
                for kind in ('greedy','sample'):
                    alive=np.ones((B,n),bool);selected=np.zeros((B,n),'f');steps=0
                    for step in range(n):
                        active=alive.any(1)
                        if not active.any():break
                        ms=mask[None,:,:]*alive[:,ix]*alive[:,:,None];deg=ms.sum(2)
                        y=x.copy();y[:,:,1]=deg/3;h=np.zeros((B,n,16),'f');bx=y@w['obs']+w['bias']
                        for tick in range(T):
                            near=(h[:,ix,:]*ms[:,:,:,None]).sum(2)/np.maximum(1,deg[:,:,None]);h=np.tanh(h@w['self']+near@w['near']+bx)
                        z=h@w['out']+w['ob'][0];legal=alive.copy();legal[~active,0]=True
                        z=np.where(legal,z,-np.inf)
                        if kind=='greedy':act=z.argmax(1)
                        else:
                            p=np.exp(z-z.max(1,keepdims=True));p/=p.sum(1,keepdims=True);act=np.minimum((u[:,step,None]>np.cumsum(p,1)).sum(1),n-1);bad=~alive[np.arange(B),act]&active
                            if bad.any():act[bad]=np.where(alive[bad],np.arange(n),-1).max(1)
                        choose(AA,alive,selected,act,active);steps+=int(active.sum())
                    assert not alive.any()
                    q,valid,_=base.verify(selected,e,'mis');assert valid.all()
                    row[f'{T}-{kind}']=dict(mean=float(q.mean()),best=float(q.max()),n=B,decisions=steps,raw=q.tolist())
            rows.append(dict(score=row,ref=ref))
        out[key]=rows
    return out
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--seed',type=int,required=True);p.add_argument('--mode',choices=['fixed','noise30'],required=True);p.add_argument('--bank',required=True);p.add_argument('--out',required=True);train(p.parse_args())
