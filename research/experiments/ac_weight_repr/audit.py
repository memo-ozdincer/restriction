import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import sys,json,hashlib,time
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'ac_barriers'))
import graph
import run as native
P=HERE.parent/'ac_barriers'/'results'
B=json.loads((P/'bank.json').read_text())
ST,T,L=graph.graph(11)
assert hashlib.sha256(T.tobytes()).hexdigest()==B['transition_sha256']
BANK,D,LOW=graph.make_bank(ST,T,L,11)
F=native.encode(ST).astype(np.float32)
N=len(ST); G=L==2; LOWMASK=LOW>=0
LEGAL=T>=0
rows,cols=np.where(LEGAL)
indptr=np.concatenate([[0],np.cumsum(LEGAL.sum(1))])
cols=T[rows,cols]
ROOT=340520; H=64
ROOTS=np.array([r['root'] for r in BANK])
GROUPS={f'{s}_{l}':np.array([r['root'] for r in BANK if r['split']==s and r['label']==l]) for s in ('train','test') for l in ('barrier','control','moderate')}
def load(seed,mode):
    with np.load(P/f'seed{seed}-{mode}.npz') as z:return [z[f'w{i}'] for i in range(4)]
def probs(w,return_hidden=False):
    h=np.tanh(F@w[0]+w[1])
    logit=h@w[2]+w[3]
    logit[~LEGAL]=-1e9
    p=np.exp(logit-logit.max(1,keepdims=True))
    p/=p.sum(1,keepdims=True)
    p=p.astype(np.float64);p/=p.sum(1,keepdims=True)
    return (p,h) if return_hidden else p
def exact(w,detail=False):
    return exact_p(probs(w),detail)
def exact_p(p,detail=False):
    mat=csr_matrix((p[LEGAL],cols,indptr),shape=(N,N))
    v=np.stack((G,LOWMASK),axis=1).astype(float)
    for k in range(H):
        prev=v
        v=mat@v;v[G,0]=1;v[LOWMASK,1]=1
    ans=dict(root_success=float(v[ROOT,0]),root_entry=float(v[ROOT,1]),root_conditional=float(v[ROOT,0]/v[ROOT,1]),
             groups={k:float(v[rr,0].mean()) for k,rr in GROUPS.items()},
             roots=[dict(root=int(i),solve=float(v[i,0]),entry=float(v[i,1])) for i in ROOTS])
    if detail:
        legal=np.flatnonzero(LEGAL[ROOT]); q=prev[T[ROOT,legal],0]; g=v[ROOT,0]
        ans['first_conditional']=[dict(action=int(a),base=float(p[ROOT,a]),q_after=float(q[j]),success=float(p[ROOT,a]*q[j]/g),failure=float(p[ROOT,a]*(1-q[j])/(1-g))) for j,a in enumerate(legal)]
    return ans
def interp(a,b,t):return [(x+t*(y-x)).astype(np.float32) for x,y in zip(a,b)]
def randomdelta(a,b,seed,scale):
    rng=np.random.default_rng(seed)
    out=[]
    for x,y in zip(a,b):
        r=rng.normal(size=x.shape); r*=np.linalg.norm(y-x)*scale/np.linalg.norm(r)
        out.append((x+r).astype(np.float32))
    return out
def cka(a,b):
    a=a-a.mean(0);b=b-b.mean(0)
    return float(np.linalg.norm(a.T@b)**2/(np.linalg.norm(a.T@a)*np.linalg.norm(b.T@b)))
def patch(a,b,units):
    w=[x.copy() for x in a]
    w[0][:,units]=b[0][:,units];w[1][units]=b[1][units];w[2][units,:]=b[2][units,:]
    return w
def main():
    start=time.monotonic();out=[];stats=[]
    for seed in (42,43,44,45):
        c,a,b=[load(seed,k) for k in ('common','ordinary','branch')]
        arms={'common':c,'ordinary':a,'branch':b,'donor_trunk':b[:2]+a[2:],'donor_head':a[:2]+b[2:]}
        for t in (-.5,.25,.5,.75,1.5):arms[f'interp{t}']=interp(a,b,t)
        for j in range(3):arms[f'random{j}']=randomdelta(a,b,seed*100+j,.5)
        h1=np.tanh(F@a[0]+a[1]);h2=np.tanh(F@b[0]+b[1]);hc=np.tanh(F@c[0]+c[1])
        subset=np.random.default_rng(1703).choice(N,32768,replace=False)
        stats.append(dict(seed=seed,cka_ordinary_branch=cka(h1[subset],h2[subset]),cka_common_ordinary=cka(hc[subset],h1[subset]),cka_common_branch=cka(hc[subset],h2[subset]),
                          unit_root_delta=(h2[ROOT]-h1[ROOT]).tolist(),root_ordinary=h1[ROOT].tolist(),root_branch=h2[ROOT].tolist(),
                          block_norm=[float(np.linalg.norm(y-x)) for x,y in zip(a,b)]))
        if seed==45:
            delta=np.sum((b[0]-a[0])**2,axis=0)/np.sum((b[0]-a[0])**2)+(b[1]-a[1])**2/np.sum((b[1]-a[1])**2)+np.sum((b[2]-a[2])**2,axis=1)/np.sum((b[2]-a[2])**2)
            order=np.argsort(delta)
            for k in (4,8,16):
                r=np.random.default_rng(704+k)
                for name,u in [('top',order[-k:]),('bottom',order[:k])]+[(f'rand{j}',r.choice(32,k,replace=False)) for j in range(3)]:
                    arms[f'patch_{k}_{name}']=patch(a,b,u)
            stats[-1]['ranked_units']=order.tolist()
        for name,w in arms.items():
            res=exact(w,detail=name in ('common','ordinary','branch'))
            out.append(dict(seed=seed,arm=name,**res))
            print(seed,name,round(res['root_success'],5),round(res['groups']['test_barrier'],5),'elapsed',round(time.monotonic()-start),flush=True)
        (HERE/'results.json').write_text(json.dumps(dict(rows=out,representation=stats,graph_sha=B['transition_sha256'],elapsed=time.monotonic()-start),indent=2))
    ref=json.loads((P/'route_audit.json').read_text())
    for a in ('ordinary','branch'):
        row=next(r for r in out if r['seed']==45 and r['arm']==a);old=next(r for r in ref if r['arm']==a)
        assert abs(row['root_success']-old['exact_success'])<2e-5,(row['root_success'],old['exact_success'])
    print('Baseline check passed',flush=True)
if __name__=='__main__':main()
