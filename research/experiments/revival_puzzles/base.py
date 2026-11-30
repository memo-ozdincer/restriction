import argparse,copy,hashlib,json,time
from pathlib import Path
from collections import defaultdict,Counter,deque
from concurrent.futures import ProcessPoolExecutor
import numpy as np
SEEDS=[42,43,44,45]
ACTIONS=6
G=8;B=32;PRE=600;POST=900;SOURCE=128
MODES=('ordinary-extra','own-matched','peer-matched','own-switch','peer-switch')
def sliding(s,a):
    z=s.index(0);r,c=divmod(z,3);dr,dc=((-1,0),(1,0),(0,-1),(0,1))[a]
    rr,cc=r+dr,c+dc
    if not (0<=rr<2 and 0<=cc<3):return None
    j=rr*3+cc;v=list(s);v[z],v[j]=v[j],v[z];return tuple(v)
def hanoi(s,a):
    i,j=[(i,j) for i in range(3) for j in range(3) if i!=j][a]
    x=next((k for k,p in enumerate(s) if p==i),len(s))
    y=next((k for k,p in enumerate(s) if p==j),len(s))
    if x>=y:return None
    v=list(s);v[x]=j;return tuple(v)
FLOOR=tuple(i for i in range(25) if i//5 in (1,2,3) and i%5 in (1,2,3,4)) # right edge floor; explicit bounds below
FLOOR=tuple(i for i in range(36) if i//6 in (1,2,3,4) and i%6 in (1,2,3,4) and i!=14)
TARGET=(9,21)
def sokoban(s,a):
    p,*boxes=s;dr,dc=((-1,0),(1,0),(0,-1),(0,1))[a];d=6*dr+dc;q=p+d
    if q not in FLOOR:return None
    if q in boxes:
        if q+d not in FLOOR or q+d in boxes:return None
        boxes=[q+d if x==q else x for x in boxes]
    return (q,*sorted(boxes))
def setup(domain):
    global ST,T,GOAL,D,F,TRAIN,TEST,H,MOVE,A
    import itertools
    if domain=='sliding':
        ST=list(itertools.permutations(range(6)));MOVE=sliding;A=4;H=32; goal=lambda s:s==(1,2,3,4,5,0)
        X=np.eye(6,dtype='f')[np.array(ST)].reshape(len(ST),-1); ranges=(3,10,11,18)
    elif domain=='hanoi':
        ST=list(itertools.product(range(3),repeat=4));MOVE=hanoi;A=6;H=24;goal=lambda s:s==(2,)*4
        X=np.eye(3,dtype='f')[np.array(ST)].reshape(len(ST),-1); ranges=(2,8,9,15)
    else:
        ST=[(p,*b) for b in itertools.combinations(FLOOR,2) for p in FLOOR if p not in b];MOVE=sokoban;A=4;H=40;goal=lambda s:tuple(s[1:])==TARGET
        X=np.zeros((len(ST),36,2),'f')
        for i,(p,*bb) in enumerate(ST):X[i,p,0]=1;X[i,bb,1]=1
        X=X.reshape(len(ST),-1);ranges=(3,9,10,20)
    ids={s:i for i,s in enumerate(ST)};T=np.array([[ids.get(MOVE(s,a),-1) for a in range(A)] for s in ST],np.int32)
    GOAL=np.array([goal(s) for s in ST]);rev=[[] for s in ST]
    for i in range(len(ST)):
        for j in T[i]:
            if j>=0:rev[j].append(i)
    D=np.full(len(ST),-1);q=list(np.flatnonzero(GOAL));D[q]=0
    for j in q:
        for i in rev[j]:
            if D[i]<0:D[i]=D[j]+1;q.append(i)
    F=X
    rng=np.random.default_rng(123)
    lo,hi,l2,h2=ranges
    # Sample up to four per distance for training, retain disjoint similar and harder roots.
    TRAIN=[]
    for d in range(lo,hi+1):
        r=rng.permutation(np.flatnonzero(D==d));TRAIN.extend(r[:min(4,max(1,len(r)//2))])
    TRAIN=np.array(TRAIN,dtype=np.int32);TEST=np.setdiff1d(np.flatnonzero((D>=lo)&(D<=h2)),TRAIN)
    assert len(TEST)>0 and len(TRAIN)>0
    print(domain,len(ST),len(TRAIN),len(TEST),int(D.max()),flush=True)
class Pol:
    def __init__(self,s):
        r=np.random.default_rng(s);self.w=[(r.normal(0,.15,(F.shape[1],64))).astype('f'),np.zeros(64,'f'),r.normal(0,.15,(64,A)).astype('f'),np.zeros(A,'f')];self.m=[np.zeros_like(x) for x in self.w];self.v=copy.deepcopy(self.m);self.n=0
    def probs(self,s,cache=False):
        x=F[s];h=np.tanh(x@self.w[0]+self.w[1]);z=h@self.w[2]+self.w[3]
        legal=T[s]>=0
        # deadlocks: padded no-op distribution (never solve); all moves legal mask except fully dead states
        legal=legal.copy();legal[~legal.any(1),0]=True
        z=np.where(legal,z,-1e9);p=np.exp(z-z.max(1,keepdims=True));p/=p.sum(1,keepdims=True)
        return (p,x,h) if cache else p
    def learn(self,s,a,adv):
        if not np.any(adv):return
        p,x,h=self.probs(s,True);p[np.arange(len(a)),a]-=1;p*=(-adv[:,None]/len(a));dh=(p@self.w[2].T)*(1-h*h)
        g=[x.T@dh,dh.sum(0),h.T@p,p.sum(0)];self.n+=1
        for i in range(4):
            self.m[i]=.9*self.m[i]+.1*g[i];self.v[i]=.999*self.v[i]+.001*g[i]**2;self.w[i]+=.008*(self.m[i]/(1-.9**self.n))/(np.sqrt(self.v[i]/(1-.999**self.n))+1e-8)
    def digest(self):return hashlib.sha256(b''.join(x.tobytes() for x in self.w+self.m+self.v)+str(self.n).encode()).hexdigest()
def check(root,actions):
    s=list(ST[root])
    for a in actions:
        a=int(a)
        if MOVE is hanoi:
            pegs=[[d for d,p in enumerate(s) if p==j] for j in range(3)]
            i,j=divmod(a,2);j+=j>=i
            assert pegs[i] and (not pegs[j] or pegs[i][0]<pegs[j][0])
            s[pegs[i][0]]=j
        elif MOVE is sliding:
            i=s.index(0);j=i+(-3,3,-1,1)[a]
            assert 0<=j<6 and (a<2 or j//3==i//3);s[i],s[j]=s[j],0
        else:
            i=s[0];d=(-6,6,-1,1)[a];j=i+d
            assert j in FLOOR
            if j in s[1:]:
                assert j+d in FLOOR and j+d not in s[1:]
                s[1+s[1:].index(j)]=j+d;s[1:]=sorted(s[1:])
            s[0]=j
    return tuple(s)
def rollout(p,roots,starts,prefix,rng):
    n=len(roots);s=starts.copy();depth=np.array([len(x) for x in prefix]);win=GOAL[s].copy();ss=np.full((H,n),-1,np.int32);aa=ss.copy()
    for t in range(H):
        ids=np.flatnonzero(~win&(depth+t<H)&(T[s]>=0).any(1))
        if len(ids)==0:break
        st=s[ids];prob=p.probs(st);cs=prob.cumsum(1,dtype=np.float64);a=(cs<rng.random((len(ids),1))*cs[:,-1:]).sum(1);ss[t,ids]=st;aa[t,ids]=a;s[ids]=T[st,a];assert np.all(s[ids]>=0);win[ids]=GOAL[s[ids]]
    for j in np.flatnonzero(win):
        end=check(roots[j],prefix[j]+aa[:,j][aa[:,j]>=0].tolist())
        assert GOAL[LOOKUP[end]]
    return ss,aa,win
def phase(p,seed,start,end,mode,bank=None):
    totals=Counter();hist=Counter()
    for u in range(start,end):
        r=np.random.default_rng(seed*100000+u);roots=r.choice(TRAIN,G);roots=np.repeat(roots,B);starts=roots.copy();pre=[[] for _ in roots]
        for g in range(G//2):
            root=int(roots[g*B]);ds=sorted(bank[root]) if bank is not None else []
            if not ds:continue
            d=ds[r.integers(len(ds))];row=bank[root][d][r.integers(len(bank[root][d]))];sl=slice(g*B,(g+1)*B);starts[sl]=row[0];pre[sl]=[row[1]]*B;hist[(root,d)]+=B
        ss,aa,win=rollout(p,roots,starts,pre,np.random.default_rng(seed*100000+u+9000000))
        # fixed per-time return baseline; absorbing successes no longer active
        ret=np.zeros_like(ss,dtype='f')
        for i in np.flatnonzero(win):ret[:max(1,(aa[:,i]>=0).sum()),i]=1
        v=ret.reshape(H,G,B);adv=(v-v.mean(2,keepdims=True)).reshape(H,G*B)
        active=ss>=0;p.learn(ss[active],aa[active],adv[active]);totals['active']+=int(active.sum());totals['hits']+=int(win.sum());totals['padded']+=H*G*B
    return dict(totals),[[int(k[0]),int(k[1]),v] for k,v in sorted(hist.items())]
def exact(p):
    v=GOAL.astype(float);pr=p.probs(np.arange(len(ST))).astype(float);pr/=pr.sum(1,keepdims=True)
    tr=np.maximum(T,0)
    for _ in range(H):
        vnew=(pr*v[tr]*(T>=0)).sum(1);vnew[GOAL]=1;v=vnew
    return v
def source(p,seed):
    out=[];active=0;success=0;r=np.random.default_rng(seed+222)
    for root in TRAIN:
        rs=np.full(SOURCE,root);ss,aa,win=rollout(p,rs,rs.copy(),[[] for _ in rs],r);active+=int((ss>=0).sum());success+=int(win.sum())
        for j in np.flatnonzero(win):
            a=aa[:,j][aa[:,j]>=0].tolist()
            if len(a)<2:continue
            d=int(r.integers(1,len(a)));state=int(ss[d,j]);assert check(root,a[:d])==ST[state];out.append((int(root),d,state,a[:d],a[d:]))
    return out,active,success
def match(seed,sources):
    o=defaultdict(lambda:defaultdict(list));p=defaultdict(lambda:defaultdict(list))
    for s,rows,_,_ in sources:
        dst=o if s==seed else p
        for root,d,state,prefix,suffix in rows:dst[root][d].append((state,prefix))
    om=defaultdict(dict);pm=defaultdict(dict);r=np.random.default_rng(seed+715)
    for root in TRAIN:
        for d in sorted(o[root].keys()&p[root].keys()):
            k=min(len(o[root][d]),len(p[root][d]));om[root][d]=[o[root][d][i] for i in r.choice(len(o[root][d]),k,replace=False)];pm[root][d]=[p[root][d][i] for i in r.choice(len(p[root][d]),k,replace=False)]
    return om,pm
def common(seed):
    p=Pol(seed);t,_=phase(p,seed,0,PRE,'ordinary');src,active,success=source(p,seed);return seed,p,t,src,active,success,exact(p).tolist()
def worker(item):
    seed,p,mode,own,peer=item;q=copy.deepcopy(p);extra=(SOURCE*len(TRAIN))//(G*B)
    assert extra*G*B==SOURCE*len(TRAIN) or mode!='ordinary-extra'
    bank=own if mode.startswith('own') else peer if mode.startswith('peer') else None
    t,h=phase(q,seed,PRE,PRE+600,mode,bank);sw=exact(q).tolist()
    t2,h2=phase(q,seed,PRE+600,PRE+POST+(extra if mode=='ordinary-extra' else 0),mode,None if mode.endswith('switch') else bank);v=exact(q)
    t=dict(Counter(t)+Counter(t2));h=h+h2
    return dict(seed=seed,mode=mode,digest=p.digest(),tot=t,restore=h,values=v.tolist(),switch=sw,weights=[x.tolist() for x in q.w])
def main():
    global LOOKUP,TRAIN
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--domain',choices=['sliding','hanoi','sokoban'],required=True);a=ap.parse_args()
    setup(a.domain);LOOKUP={s:i for i,s in enumerate(ST)}
    # Make acquisition budget divisible by update batch for exact padded accounting.
    if len(TRAIN)%2:TRAIN.resize(len(TRAIN)-1,refcheck=False)
    st=time.monotonic()
    import multiprocessing as mp
    with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as pool:pre=list(pool.map(common,SEEDS))
    sources=[(s,src,active,succ) for s,p,t,src,active,succ,v in pre]
    jobs=[]
    for s,p,*_ in pre:
        o,b=match(s,sources)
        for mode in MODES:jobs.append((s,p,mode,o,b))
    with ProcessPoolExecutor(20,mp_context=mp.get_context('fork')) as pool:res=list(pool.map(worker,jobs))
    for s in SEEDS:
        o=next(r for r in res if r['seed']==s and r['mode']=='own-matched');p=next(r for r in res if r['seed']==s and r['mode']=='peer-matched');assert o['restore']==p['restore']
        os=next(r for r in res if r['seed']==s and r['mode']=='own-switch');ps=next(r for r in res if r['seed']==s and r['mode']=='peer-switch');assert os['restore']==ps['restore']
    out=dict(domain=a.domain,seconds=time.monotonic()-st,states=ST,dist=D.tolist(),train=TRAIN.tolist(),test=TEST.tolist(),H=H,pre=[dict(seed=s,digest=p.digest(),tot=t,source_active=active,source_success=succ,source_count=len(src),values=v) for s,p,t,src,active,succ,v in pre],results=res,source=sources)
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(out,separators=(',',':')))
if __name__=='__main__':main()
