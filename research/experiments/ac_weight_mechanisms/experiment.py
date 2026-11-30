"""Verified terminal-reward AC, protection-state-conditioned parameter noise."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys, json, argparse, hashlib, copy, time
from pathlib import Path
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import numpy as np
HERE=Path(__file__).resolve().parent
BASE=HERE/'baseline'
if not BASE.exists(): BASE=HERE.parent/'ac_barriers'
sys.path.insert(0,str(BASE)); import run as r

SHAPES=((100,32),(32,),(32,12),(12,)); SIZES=np.array([np.prod(s) for s in SHAPES]); P=int(SIZES.sum())

def flat(w):return np.concatenate([v.reshape(-1) for v in w]).astype(np.float64)
def unflat(v):return [x.reshape(s).astype(np.float32) for x,s in zip(np.split(v,np.cumsum(SIZES)[:-1]),SHAPES)]
def load(seed,arm):
    p=r.Policy(seed)
    with np.load(BASE/'results'/f'seed{seed}-{arm}.npz') as z:p.w=[z[f'w{i}'] for i in range(4)]
    return p

def shifted(p,d):
    q=copy.copy(p); q.w=unflat(flat(p.w)+d);return q

def init():
    r.CAP=11;r.ST,r.T,r.L=r.graph(11);r.BANK,r.D,r.LOW=r.make_bank(r.ST,r.T,r.L,11);r.F=r.encode(r.ST)
    expected=json.loads((BASE/'results'/'bank.json').read_text())['transition_sha256'];assert hashlib.sha256(r.T.tobytes()).hexdigest()==expected

def select_protection(p,seed,n=64):
    rng=np.random.default_rng(seed)
    train=np.array([t['root'] for t in r.BANK if t['split']=='train'],np.int32)
    roots=np.repeat(train,16)
    out=r.rollout([p],roots,roots.copy(),[[]]*len(roots),64,rng)
    # Distinct state IDs from verified successful trajectories, no privileged labels.
    good=np.unique(out['S'][:,out['won']]);good=good[good>=0]
    assert len(good)>=n, len(good)
    sample=rng.choice(good,n,replace=False); rest=np.setdiff1d(good,sample)
    independent=rng.choice(rest,min(n,len(rest)),replace=False)
    return sample,independent,int(out['calls']),int(out['won'].sum())

def jacobian(p,states):
    prob,x,h=p.probs(states,True);rows=[]
    for k in range(len(states)):
        for a in np.flatnonzero(r.T[states[k]]>=0):
            q=-prob[k].astype(np.float64);q[a]+=1
            dh=(p.w[2]@q)*(1-h[k]**2)
            rows.append(flat([np.outer(x[k],dh),dh,np.outer(h[k],q),q])*np.sqrt(float(prob[k,a])))
    return np.stack(rows)

def basis(p,states):
    J=jacobian(p,states); Gram=J@J.T
    val,vec=np.linalg.eigh(Gram);keep=val>val[-1]*1e-9
    U=J.T@vec[:,keep]/np.sqrt(val[keep]); assert np.max(np.abs(U.T@U-np.eye(U.shape[1])))<1e-5
    return U,J,val[keep]

def direction(U,z,mode):
    if mode=='null':z=z-U@(U.T@z)
    if mode=='row':z=U@(U.T@z)
    return z/np.linalg.norm(z)

def kl(p,q,s):
    a=p.probs(s).astype(np.float64);b=q.probs(s).astype(np.float64)
    return np.sum(a*(np.log(np.maximum(a,1e-300))-np.log(np.maximum(b,1e-300))),axis=1)

def evaluate(p,seed,n):
    roots=np.repeat([t['root'] for t in r.BANK],n).astype(np.int32)
    out=r.rollout([p],roots,roots.copy(),[[]]*len(roots),64,np.random.default_rng(seed))
    rows=[]
    for i,t in enumerate(r.BANK):
        sl=slice(i*n,(i+1)*n)
        rows.append(dict(root=t['root'],split=t['split'],label=t['label'],wins=int(out['won'][sl].sum()),n=n))
    return rows

def score(p,seed,n):
    rows=evaluate(p,seed,n);out={}
    for split in ('train','test'):
        for label in ('barrier','control','moderate'):
            a=[q for q in rows if q['split']==split and q['label']==label];out[f'{split}_{label}']=sum(q['wins'] for q in a)/sum(q['n'] for q in a)
    return out,rows

def exact(p):
    n=len(r.ST);T=r.T.copy();T[T<0]=n
    pr=np.concatenate([p.probs(np.arange(i,min(i+8192,n))) for i in range(0,n,8192)]).astype(np.float64);pr/=pr.sum(1,keepdims=True)
    goals=np.flatnonzero(r.L==2);v=np.zeros(n+1);v[goals]=1
    for _ in range(64):v[:n]=(pr*v[T]).sum(1);v[goals]=1
    return [dict(root=t['root'],split=t['split'],label=t['label'],prob=float(v[t['root']])) for t in r.BANK]

def frozen(seed,out):
    p=load(seed,'ordinary');theta=flat(p.w); states,ind,calls,success=select_protection(p,seed+51000);U,J,eig=basis(p,states)
    unprotected=np.random.default_rng(seed+73000).choice(len(r.ST),256,replace=False)
    train=np.array([t['root'] for t in r.BANK if t['split']=='train'],np.int32)
    base_score,_=score(p,seed+90000,64); rows=[]; ex={'base':exact(p)}
    for i in range(4):
        z=np.random.default_rng(seed+80000+i).normal(size=P)
        for frac in (.01,.05,.1,.25):
            for mode in ('iso','null','row'):
                d=direction(U,z,mode)*np.linalg.norm(theta)*frac;q=shifted(p,d)
                sc,_=score(q,seed+90000,64)
                klp=float(kl(p,q,states).mean()); kli=float(kl(p,q,ind).mean());klu=float(kl(p,q,unprotected).mean()); klt=float(kl(p,q,train).mean())
                rows.append(dict(index=i,frac=frac,mode=mode,norm=float(np.linalg.norm(d)),jac_sq=float(np.sum((J@d)**2)),kl_protected=klp,kl_independent=kli,kl_unprotected=klu,kl_train_roots=klt,**sc))
                # Exact predeclared audit at largest scale/direction zero (not favorable selection)
                if i==0 and frac==.25: ex[mode]=exact(q)
    payload=dict(seed=seed,states=states.tolist(),independent=ind.tolist(),unprotected=unprotected.tolist(),rank=U.shape[1],jac_eigenvalue=[float(eig[0]),float(eig[-1])],base=base_score,exact=ex,rows=rows,protection_calls=calls,protection_success=success)
    (out/f'frozen-{seed}.json').write_text(json.dumps(payload,indent=2));print('frozen',seed,'rank',U.shape[1],flush=True)

# Training uses frozen noise directions from a protected subspace. Gradients are scored at actual
# generating weights, then transferred additively to mean. Central update evaluates an ordinary policy.
def gradient(p,ss,aa,adv,den):
    g=[np.zeros_like(w) for w in p.w]
    for j in range(0,len(ss),4096):
        s,a,b=ss[j:j+4096],aa[j:j+4096],adv[j:j+4096]
        prob,x,h=p.probs(s,True);z=-prob;z[np.arange(len(a)),a]+=1;z*=b[:,None]/den
        g[2]+=h.T@z;g[3]+=z.sum(0);u=(z@p.w[2].T)*(1-h*h);g[0]+=x.T@u;g[1]+=u.sum(0)
    return g

def adam(p,g):
    if not any(np.any(q!=0) for q in g):return False
    p.n+=1
    for i in range(4):
        p.m[i]=.9*p.m[i]+.1*g[i];p.v[i]=.999*p.v[i]+.001*g[i]*g[i]
        p.w[i]+=.008*(p.m[i]/(1-.9**p.n))/(np.sqrt(p.v[i]/(1-.999**p.n))+1e-8)
    return True

def train(seed,mode,frac,out):
    p=load(seed,'ordinary');theta=flat(p.w);norm=np.linalg.norm(theta)*frac
    roots_h=[t['root'] for t in r.BANK if t['split']=='train' and t['label']!='moderate']; roots_m=[t['root'] for t in r.BANK if t['split']=='train' and t['label']=='moderate']
    rng=np.random.default_rng(seed+99000); noise_rng=np.random.default_rng(seed+66000);tot=defaultdict(int); logs=[]; start=time.monotonic()
    for u in range(300):
        if u%100==0:
            states,ind,calls,succ=select_protection(p,seed+200000+u);U,J,eig=basis(p,states);tot['protection_calls']+=calls
        taskrng=np.random.default_rng(seed*100003+1500+u)
        groots=taskrng.choice(roots_h,4).tolist()+taskrng.choice(roots_m,4).tolist(); data=[];adv_data=[];policies=[]
        # All noise arms and ordinary have matched task schedule and group structure.
        for i,root in enumerate(groots):
            z=noise_rng.normal(size=P)
            noisy=u<200 and i in (0,1,4,5) and mode!='ordinary'
            if noisy:
                dr=direction(U,z,'iso' if mode=='isokl' else mode)
                d=dr*norm
                if mode=='isokl':
                    # Match successful-state functional drift to the projected perturbation
                    # of the same Gaussian draw; calibrate with training-only protection states.
                    target=max(0.,float(kl(p,shifted(p,direction(U,z,'null')*norm),states).mean()))
                    lo,hi=0.,1.
                    for _ in range(8):
                        mid=(lo+hi)/2
                        if kl(p,shifted(p,d*mid),states).mean()<target:lo=mid
                        else:hi=mid
                    d*=((lo+hi)/2)
                    tot['isokl_scale_sum']+=((lo+hi)/2)
                q=shifted(p,d)
            else:q=p
            if noisy:
                tot['noise_groups']+=1;logs_kl=float(kl(p,q,states).mean());tot['kl_sum']+=logs_kl
            roots=np.full(32,root,np.int32)
            res=r.rollout([q],roots,roots.copy(),[[]]*32,64,rng)
            rets=np.cumsum(res['R'][::-1],axis=0)[::-1];adv=rets-rets.mean(axis=1,keepdims=True);active=res['S']>=0
            data.append((res['S'][active],res['AC'][active],adv[active]));policies.append(q)
            tot['calls']+=int(res['calls']);tot['wins']+=int(res['won'].sum());tot['replay_moves']+=res['replay_moves'];tot['padded']+=2048
            if noisy:tot['noise_wins']+=int(res['won'].sum())
        n=sum(len(x[0]) for x in data);g=[np.zeros_like(w) for w in p.w]
        for q, (s,a,b) in zip(policies,data):
            gg=gradient(q,s,a,b,n)
            for k in range(4):g[k]+=gg[k]
        tot['updates']+=int(adam(p,g))
        if (u+1)%100==0:
            sc,rs=score(p,seed+990001,128);logs.append(dict(update=u+1,totals=dict(tot),metrics=sc,rows=rs))
    e=exact(p);p.save(out/f'train-{seed}-{mode}.npz'); payload=dict(seed=seed,mode=mode,frac=frac,norm=float(norm),totals=dict(tot),logs=logs,exact=e,elapsed=time.monotonic()-start)
    (out/f'train-{seed}-{mode}.json').write_text(json.dumps(payload,indent=2));print('train',seed,mode,logs[-1]['metrics'],flush=True)

def worker(x):
    stage,seed,mode,frac,out=x
    if stage=='frozen':frozen(seed,out)
    else:train(seed,mode,frac,out)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--stage',choices=['frozen','train'],required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--frac',type=float,default=.25);ap.add_argument('--seeds',nargs='+',type=int,default=[42,43,44,45]);ap.add_argument('--workers',type=int,default=4);a=ap.parse_args();a.out.mkdir(parents=True,exist_ok=True);init()
    jobs=[(a.stage,s,m,a.frac,a.out) for s in a.seeds for m in (['iso'] if a.stage=='frozen' else ['ordinary','iso','null','isokl'])]
    if a.workers==1:
        for j in jobs:worker(j)
    else:
        import multiprocessing as mp
        with ProcessPoolExecutor(max_workers=a.workers,mp_context=mp.get_context('fork')) as ex:list(ex.map(worker,jobs))
if __name__=='__main__':main()
