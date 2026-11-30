import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import argparse,copy,hashlib,json,time
from collections import Counter,defaultdict,deque
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
H=12;G=8;B=32;PRE=600;POST=900;A=12;N=4
ROOT=(1,2,4,8);ACT=[(i,j) for i in range(N) for j in range(N) if i!=j]
ARMS=['ordinary','uniform','uniform-full','mixed','mixed-full','drift']
def move(s,a):
    i,j=ACT[int(a)];r=list(s);r[i]^=r[j];return tuple(r)
def setup():
    global ST,T,D,F,TRAIN,TEST,LOOKUP,GOAL,TRUTH
    ST=[ROOT];LOOKUP={ROOT:0};edges=[];dist=[0]
    for s in ST:
        row=[]
        for a in range(A):
            t=move(s,a)
            if t not in LOOKUP:LOOKUP[t]=len(ST);ST.append(t);dist.append(dist[LOOKUP[s]]+1)
            row.append(LOOKUP[t])
        edges.append(row)
    T=np.asarray(edges,np.int32);D=np.asarray(dist,np.int16);GOAL=D==0
    assert len(ST)==20160
    F=np.eye(16,dtype=np.float32)[np.array(ST)].reshape(len(ST),-1)
    rng=np.random.default_rng(20261130);train=[]
    for d in range(2,9):
        r=rng.permutation(np.where(D==d)[0]);train.extend(r[:min(8,len(r)//2)])
    TRAIN=np.asarray(train,np.int32);TEST=np.setdiff1d(np.flatnonzero(D>=2),TRAIN)
    print('graph',len(ST),'distance counts',np.bincount(D).tolist(),'train',len(TRAIN),'test',len(TEST),flush=True)
    # All edges checked using independent operation on full linear map truth table.
    truth=[]
    for s in ST:
        truth.append(tuple(sum(((r&x).bit_count()&1)<<i for i,r in enumerate(s)) for x in range(16)))
    TRUTH=truth
    for a,(i,j) in enumerate(ACT):
        for s,t in enumerate(T[:,a]):assert tuple(x^(((x>>j)&1)<<i) for x in truth[s])==truth[t]
    return hashlib.sha256(T.tobytes()+D.tobytes()).hexdigest()
def replay(root,seq):
    mapping=TRUTH[root]
    for a in seq:
        i,j=ACT[int(a)]
        mapping=tuple(x^(((x>>j)&1)<<i) for x in mapping)
    return mapping==tuple(range(16))
class Policy:
    def __init__(self,seed):
        rng=np.random.default_rng(seed);self.w=[rng.normal(0,.15,(F.shape[1],64)).astype('f'),np.zeros(64,'f'),rng.normal(0,.15,(64,A)).astype('f'),np.zeros(A,'f')]
        self.m=[np.zeros_like(a) for a in self.w];self.v=copy.deepcopy(self.m);self.n=0
    def probs(self,s,cache=False):
        x=F[s];h=np.tanh(x@self.w[0]+self.w[1]);z=h@self.w[2]+self.w[3];p=np.exp(z-z.max(1,keepdims=True));p/=p.sum(1,keepdims=True)
        return (p,x,h) if cache else p
    def grad(self,s,a,adv,denom):
        p,x,h=self.probs(s,True);p[np.arange(len(a)),a]-=1;p*=(-adv[:,None]/denom);dh=(p@self.w[2].T)*(1-h*h)
        return [x.T@dh,dh.sum(0),h.T@p,p.sum(0)]
    def learn(self,g):
        if not any(np.any(x) for x in g):return
        self.n+=1
        for i in range(4):
            self.m[i]=.9*self.m[i]+.1*g[i];self.v[i]=.999*self.v[i]+.001*g[i]**2
            self.w[i]+=.008*(self.m[i]/(1-.9**self.n))/(np.sqrt(self.v[i]/(1-.999**self.n))+1e-8)
    def digest(self):
        return hashlib.sha256(b''.join(x.tobytes() for x in self.w+self.m+self.v)+str(self.n).encode()).hexdigest()
class Bank:
    def __init__(self):
        self.rows=defaultdict(lambda:defaultdict(dict));self.seen=Counter()
    def add(self,root,depth,state,pre,probs,rng,update):
        pool=self.rows[root][depth]
        if state in pool:return
        self.seen[(root,depth)]+=1
        if len(pool)>=16:
            k=int(rng.integers(self.seen[(root,depth)]))
            if k>=16:return
            del pool[list(pool)[k]]
        pool[state]=dict(pre=pre,probs=probs.copy(),win=0.,lose=0.,groups=0,update=update)
    def choose(self,root,p,mode,rng):
        ds=[d for d,x in self.rows[root].items() if x]
        if not ds:return None
        depth=int(rng.choice(sorted(ds)));pool=self.rows[root][depth];states=list(pool)
        if mode.startswith('uniform') or rng.random()<.25:state=int(rng.choice(states))
        elif mode.startswith('mixed'):
            score=[(1+pool[s]['win'])*(1+pool[s]['lose'])/((2+pool[s]['win']+pool[s]['lose'])*(3+pool[s]['win']+pool[s]['lose'])) for s in states]
            best=np.flatnonzero(np.isclose(score,max(score),rtol=0,atol=1e-10));state=states[int(rng.choice(best))]
        else:
            q=p.probs(np.asarray(states));old=np.stack([pool[s]['probs'] for s in states]);m=(q+old)/2
            js=.5*((q*np.log((q+1e-30)/(m+1e-30))).sum(1)+(old*np.log((old+1e-30)/(m+1e-30))).sum(1))
            best=np.flatnonzero(np.isclose(js,js.max(),rtol=0,atol=1e-10));state=states[int(rng.choice(best))]
        return depth,state,pool[state]
def rollout(p,roots,starts,pre,rng):
    n=len(roots);s=starts.copy();depth=np.array([len(x) for x in pre]);win=GOAL[s].copy();ss=np.full((H,n),-1,np.int32);aa=ss.copy()
    for t in range(H):
        ids=np.flatnonzero(~win&(depth+t<H))
        if not len(ids):break
        st=s[ids];pr=p.probs(st);cs=pr.cumsum(1,dtype=np.float64);a=(cs<rng.random((len(ids),1))*cs[:,-1:]).sum(1)
        ss[t,ids]=st;aa[t,ids]=a;s[ids]=T[st,a];win[ids]=GOAL[s[ids]]
    for j in np.flatnonzero(win):
        path=pre[j]+aa[:,j][aa[:,j]>=0].tolist();assert len(path)<=H and replay(int(roots[j]),path)
    return ss,aa,win
def eval_policy(p):
    v=GOAL.astype(float);pr=p.probs(np.arange(len(ST))).astype(float);pr/=pr.sum(1,keepdims=True)
    for _ in range(H):
        v=(pr*v[T]).sum(1);v[GOAL]=1
    return v.tolist()
def phase(p,bank,seed,start,end,mode):
    totals=Counter();trace=[];revived=set();repaired=set();failed_once=set();later_repaired=set();events=[]
    easy=TRAIN[D[TRAIN]<=4];hard=TRAIN[D[TRAIN]>=5];assert len(easy)>0 and len(hard)>0
    for u in range(start,end):
        r=np.random.default_rng(seed*100000+u);rt=np.concatenate((r.choice(easy,G//2),r.choice(hard,G//2)));roots=np.repeat(rt,B)
        starts=roots.copy();pre=[[] for _ in roots];sel={}
        sr=np.random.default_rng(seed*100000+u+3000000)
        if mode!='ordinary':
            for g in [0,1,G//2,G//2+1]:
                result=bank.choose(int(rt[g]),p,mode,sr)
                if result is None:continue
                depth,state,row=result;sl=slice(g*B,(g+1)*B);starts[sl]=state;pre[sl]=[row['pre']]*B;sel[g]=(depth,state,row)
                totals['restored']+=B;totals['prefix_moves']+=B*depth;revived.add((int(rt[g]),depth,state))
        ss,aa,win=rollout(p,roots,starts,pre,np.random.default_rng(seed*100000+u+9000000))
        ret=np.zeros_like(ss,dtype='f')
        for i in np.flatnonzero(win):ret[:max(1,(aa[:,i]>=0).sum()),i]=1
        v=ret.reshape(H,G,B);adv=(v-v.mean(2,keepdims=True)).reshape(H,G*B);active=ss>=0
        gs=p.grad(ss[active],aa[active],adv[active],int(active.sum()))
        addS=[];addA=[];addW=[]
        for g,(d,s,row) in sel.items():
            sl=slice(g*B,(g+1)*B);k=int(win[sl].sum());key=(int(rt[g]),d,s)
            before=(1+row['win'])*(1+row['lose'])/((2+row['win']+row['lose'])*(3+row['win']+row['lose']))
            q=p.probs(np.asarray([s]))[0];old=row['probs'];m=(q+old)/2
            js=float(.5*((q*np.log((q+1e-30)/(m+1e-30))).sum()+(old*np.log((old+1e-30)/(m+1e-30))).sum()))
            if k==0:failed_once.add(key)
            elif key in failed_once:later_repaired.add(key)
            winner=np.flatnonzero(win[sl])
            suffix=aa[:,g*B+winner[0]][aa[:,g*B+winner[0]]>=0].tolist() if len(winner) else None
            events.append([u,key[0],d,s,k,u-row['update'],before,js,row['groups'],row['pre'],suffix])
            row['win']=.5*row['win']+k;row['lose']=.5*row['lose']+B-k;row['groups']+=1
            totals['branch_hits']+=k;totals['branch_mixed']+=int(0<k<B);totals['branch_groups']+=1
            if k:repaired.add((int(rt[g]),d,s))
            if mode.endswith('-full') and 0<k<B:
                q=int(rt[g]);weight=k*(1-k/B)
                for a in row['pre']:
                    addS.append(q);addA.append(a);addW.append(weight);q=int(T[q,a])
                assert q==s
                totals['prefix_gradient_tokens']+=k*d
                totals['prefix_unique_tokens']+=d
        if addS:
            gp=p.grad(np.asarray(addS),np.asarray(addA),np.asarray(addW,'f'),int(active.sum()))
            norm=lambda x:np.sqrt(sum(float((q*q).sum()) for q in x))
            combined=[a+b for a,b in zip(gs,gp)];base=norm(gs);new=norm(combined)
            gs=[a*(base/new) for a in combined] if new>0 and base>0 else gs
        # Archive only ordinary-root failures, source probabilities before update.
        ar=np.random.default_rng(seed*100000+u+4000000);branch=np.repeat([g in sel for g in range(G)],B)
        ids=np.flatnonzero(~win&~branch);depths=ar.integers(1,H,size=len(ids));states=ss[depths,ids];assert np.all(states>=0)
        if len(ids):
            source_probs=p.probs(states)
            for j,d,state,pp in zip(ids,depths,states,source_probs):
                row=aa[:d,j].tolist();bank.add(int(roots[j]),int(d),int(state),row,pp,ar,u)
        p.learn(gs)
        totals['active']+=int(active.sum());totals['padded']+=H*G*B;totals['hits']+=int(win.sum());totals['root_hits']+=int((win&~branch).sum());totals['mixed']+=sum(0<int(win[g*B:(g+1)*B].sum())<B for g in range(G))
        if (u+1)%100==0:trace.append(dict(update=u+1,**totals))
    totals['unique_revived']=len(revived);totals['unique_repaired']=len(repaired);totals['zero_then_repaired']=len(later_repaired)
    return dict(totals),trace,events
def worker(seed):
    start=time.monotonic();p=Policy(seed);bank=Bank();co,trace,_=phase(p,bank,seed,0,PRE,'ordinary');fork=p.digest();common=eval_policy(p);out=[]
    for arm in ARMS:
        q=copy.deepcopy(p);a=copy.deepcopy(bank)
        t,l,events=phase(q,a,seed,PRE,PRE+600,arm);sw=eval_policy(q);t2,l2,_=phase(q,a,seed,PRE+600,PRE+POST,'ordinary')
        out.append(dict(arm=arm,seed=seed,common_hash=fork,common=co,common_values=common,switch=sw,final=eval_policy(q),exposure=t,specialization=t2,logs=l+l2,events=events,weights=[x.tolist() for x in q.w]))
        print(seed,arm,t,'seconds',time.monotonic()-start,flush=True)
    return dict(seed=seed,results=out,elapsed=time.monotonic()-start)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--workers',type=int,default=4);a=ap.parse_args();a.out.mkdir(exist_ok=True,parents=True)
    sha=setup();(a.out/'metadata.json').write_text(json.dumps(dict(sha256=sha,states=len(ST),distances=D.tolist(),train=TRAIN.tolist(),test=TEST.tolist(),horizon=H,groups=G,batch=B,pre=PRE,post=POST),separators=(',',':')))
    import multiprocessing as mp
    with ProcessPoolExecutor(a.workers,mp_context=mp.get_context('fork')) as pool:
        for result in pool.map(worker,range(42,46)):
            (a.out/f"seed{result['seed']}.json").write_text(json.dumps(result,separators=(',',':')))
if __name__=='__main__':main()
