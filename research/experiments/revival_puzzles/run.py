import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import argparse, copy, hashlib, json, time
from pathlib import Path
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import base as b
MODES=('ordinary','uniform-suffix-switch','uniform-full-switch','adaptive-suffix-switch','adaptive-full-switch','adaptive-full')
SEEDS=(42,43,44,45)
CAP=256

class Bank:
    def __init__(self):
        self.data=defaultdict(dict);self.seen=Counter();self.retained=Counter()
    def put(self,root,depth,state,prefix,rng):
        if depth<=0 or depth>=b.H or b.GOAL[state] or state==root:return
        assert b.check(root,prefix)==b.ST[state]
        k=(depth,state);rows=self.data[root]
        if k in rows:return
        self.seen[root]+=1
        if len(rows)>=CAP:
            if rng.integers(self.seen[root])>=CAP:return
            del rows[list(rows)[int(rng.integers(len(rows)))]]
        rows[k]=[list(prefix),0.,0.,-1];self.retained[root]+=1
    def pick(self,root,adaptive,u,rng):
        rows=self.data[root]
        if not rows:return None
        depths=sorted({k[0] for k in rows});d=depths[int(rng.integers(len(depths)))]
        keys=[k for k in rows if k[0]==d]
        if not adaptive or rng.random()<.25:
            k=keys[int(rng.integers(len(keys)))];selection='uniform'
        else:
            scores=[]
            for k in keys:
                _,w,n,last=rows[k]
                factor=.8**((u-last)/100) if last>=0 else 1.
                p=(1+w*factor)/(2+n*factor)
                scores.append(p*(1-p) if n else 0.)
            mx=max(scores);ii=[i for i,s in enumerate(scores) if s==mx];k=keys[ii[int(rng.integers(len(ii)))]];selection='adaptive'
        return k,rows[k][0],selection
    def update(self,root,k,w,n,u):
        row=self.data[root][k];fac=.8**((u-row[3])/100) if row[3]>=0 else 1.
        row[1]=row[1]*fac+w;row[2]=row[2]*fac+n;row[3]=u

def gradient(p,s,a,adv,n):
    if not len(s):return [np.zeros_like(w) for w in p.w]
    z,x,h=p.probs(s,True);z[np.arange(len(a)),a]-=1;z*=(-adv[:,None]/n);dh=(z@p.w[2].T)*(1-h*h)
    return [x.T@dh,dh.sum(0),h.T@z,z.sum(0)]
def norm(g):return float(np.sqrt(sum(np.square(x,dtype=np.float64).sum() for x in g)))
def learn_full(p,s,a,adv,ps,pa,pw):
    if not len(s) or not np.any(adv):return False
    g=gradient(p,s,a,adv,len(s));n=norm(g)
    if len(ps) and n:
        h=gradient(p,np.asarray(ps),np.asarray(pa),np.asarray(pw,dtype='f'),len(s));aug=[x+y for x,y in zip(g,h)];na=norm(aug)
        if na:g=[x*np.float32(n/na) for x in aug]
    p.n+=1
    for i in range(4):
        p.m[i]=.9*p.m[i]+.1*g[i];p.v[i]=.999*p.v[i]+.001*g[i]**2;p.w[i]+=.008*(p.m[i]/(1-.9**p.n))/(np.sqrt(p.v[i]/(1-.999**p.n))+1e-8)
    return True

def phase(p,bank,seed,start,end,mode):
    total=Counter();rescues=Counter();selection=Counter();examples=[];hist=[]
    for u in range(start,end):
        r=np.random.default_rng(seed*100000+u);roots=np.repeat(r.choice(b.TRAIN,b.G),b.B);starts=roots.copy();pre=[[] for _ in roots]
        bankrng=np.random.default_rng(seed*100000+u+17000000)
        selected={}
        if mode!='ordinary':
            for g in range(b.G//2):
                root=int(roots[g*b.B]);q=bank.pick(root,mode.startswith('adaptive'),u,bankrng)
                if q is None:continue
                k,path,sel=q;d,state=k;sl=slice(g*b.B,(g+1)*b.B);starts[sl]=state;pre[sl]=[path]*b.B;selected[g]=(root,k);selection[(root,d,sel)]+=1
        ss,aa,win=b.rollout(p,roots,starts,pre,np.random.default_rng(seed*100000+u+9000000))
        ret=np.zeros_like(ss,dtype='f')
        for i in np.flatnonzero(win):ret[:max(1,(aa[:,i]>=0).sum()),i]=1
        v=ret.reshape(b.H,b.G,b.B);adv=(v-v.mean(2,keepdims=True)).reshape(b.H,b.G*b.B);active=ss>=0
        ps=[];pa=[];pw=[]
        for g,(root,k) in selected.items():
            sl=slice(g*b.B,(g+1)*b.B);w=int(win[sl].sum());bank.update(root,k,w,b.B,u);total['revival_groups']+=1;total['revival_hits']+=w;total['mixed_revival']+=int(0<w<b.B);total['zero_revival']+=int(w==0);total['all_revival']+=int(w==b.B);total['restored_prefix_moves']+=k[0]*b.B
            if w:
                rescues[(root,*k)]+=w
                if len(examples)<64:
                    i=g*b.B+int(np.flatnonzero(win[sl])[0]);examples.append([root,k[0],k[1],pre[i],aa[:,i][aa[:,i]>=0].tolist()])
            if '-full' in mode and 0<w<b.B:
                # Positive group advantage at suffix start; identical prefix repeated once weighted by verified wins.
                weight=w*(1.-w/b.B);s=root;path=pre[g*b.B]
                for a in path:ps.append(s);pa.append(a);pw.append(weight);s=int(b.T[s,a]);assert s>=0
                assert s==k[1];total['prefix_gradient_tokens']+=len(path)*w;total['prefix_unique_evals']+=len(path)
        if '-full' in mode:
            updated=learn_full(p,ss[active],aa[active],adv[active],ps,pa,pw)
        else:
            n=p.n;p.learn(ss[active],aa[active],adv[active]);updated=p.n!=n
        total['updates']+=int(updated);total['active']+=int(active.sum());total['hits']+=int(win.sum());total['padded']+=b.H*b.G*b.B
        # One actual positive-depth snapshot per failed ROOT episode, never augmented suffix.
        for i in np.flatnonzero(~win):
            if i//b.B in selected:continue
            path=aa[:,i][aa[:,i]>=0].tolist()
            if len(path)<2:continue
            d=int(bankrng.integers(1,len(path)));state=int(ss[d,i]);bank.put(int(roots[i]),d,state,path[:d],bankrng)
        if (u+1)%100==0:hist.append(dict(update=u+1,**total))
    return dict(total),hist,[[*k,w] for k,w in sorted(rescues.items())],[[*k,n] for k,n in sorted(selection.items())],examples

def setup(domain):
    b.setup(domain);b.LOOKUP={s:i for i,s in enumerate(b.ST)}
    if len(b.TRAIN)%2:b.TRAIN.resize(len(b.TRAIN)-1,refcheck=False)

def worker(item):
    seed,mode,p,bank,pre,post=item;q=copy.deepcopy(p);bank=copy.deepcopy(bank)
    mid=pre+int(post*2/3)
    first=phase(q,bank,seed,pre,mid,mode if mode!='ordinary' else 'ordinary');sw=b.exact(q).tolist();sw_digest=q.digest()
    second=phase(q,bank,seed,mid,pre+post,'ordinary' if mode.endswith('switch') or mode=='ordinary' else mode);fin=b.exact(q).tolist()
    return dict(seed=seed,mode=mode,fork=p.digest(),switch_digest=sw_digest,final_digest=q.digest(),first=first,second=second,switch=sw,values=fin,weights=[w.tolist() for w in q.w],bank=[[root,d,s,*v] for root,rows in bank.data.items() for (d,s),v in rows.items()])
def common(item):
    seed,pre=item;p=b.Pol(seed);bank=Bank();res=phase(p,bank,seed,0,pre,'ordinary');return seed,p,bank,res,b.exact(p).tolist()
def main():
    a=argparse.ArgumentParser();a.add_argument('--domain',required=True,choices=['sliding','sokoban']);a.add_argument('--out',type=Path,required=True);a.add_argument('--workers',type=int,default=24);a.add_argument('--pre',type=int,default=600);a.add_argument('--post',type=int,default=900);a.add_argument('--seeds',type=int,nargs='+',default=SEEDS);args=a.parse_args();setup(args.domain);st=time.monotonic()
    import multiprocessing as mp
    ctx=mp.get_context('fork')
    with ProcessPoolExecutor(len(args.seeds),mp_context=ctx) as ex:pre=list(ex.map(common,[(s,args.pre) for s in args.seeds]))
    jobs=[(s,m,p,bank,args.pre,args.post) for s,p,bank,*_ in pre for m in MODES]
    with ProcessPoolExecutor(args.workers,mp_context=ctx) as ex:res=list(ex.map(worker,jobs))
    result=dict(domain=args.domain,H=b.H,pre=args.pre,post=args.post,train=b.TRAIN.tolist(),test=b.TEST.tolist(),dist=b.D.tolist(),states=b.ST,transition_hash=hashlib.sha256(b.T.tobytes()).hexdigest(),common=[dict(seed=s,fork=p.digest(),result=r,values=v,bank=[[root,d,ss,*rec] for root,rows in bank.data.items() for (d,ss),rec in rows.items()]) for s,p,bank,r,v in pre],results=res,seconds=time.monotonic()-st)
    args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(json.dumps(result,separators=(',',':')))
if __name__=='__main__':main()
