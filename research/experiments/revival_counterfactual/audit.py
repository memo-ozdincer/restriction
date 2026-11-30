import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,hashlib,json,time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.sparse import csr_matrix
HERE=Path(__file__).resolve().parent
SRC=HERE.parent/'revival_ac'
sys.path.insert(0,str(SRC))
import train as b
H=64; P=SRC/'results'
def erase(root, acts):
    states=[root]; out=[]; lookup={root:0}; cur=root
    for a in acts:
        n=int(b.T[cur,a]);assert n>=0
        if n in lookup:
            pos=lookup[n]
            for x in states[pos+1:]:del lookup[x]
            states=states[:pos+1];out=out[:pos]
        else:
            out.append(a);states.append(n);lookup[n]=len(states)-1
        cur=n
    assert states[-1]==cur
    return states[:-1],out
def path_states(root,acts):
    s=[];cur=root
    for a in acts:
        s.append(cur);cur=int(b.T[cur,a]);assert cur>=0
    return s,cur
def worker(seed):
    rows=json.loads((P/f'fixed_bank_seed{seed}.json').read_text())['rows']
    for r in rows:
        s,ep=path_states(r['root'],r['prefix'])
        assert ep==r['state'] and b.replay(b.ST[r['root']],r['prefix'],11)==b.ST[ep]
        full=b.replay(b.ST[r['root']],r['failed_path'],11)
        assert b.length(full)!=2
        es,ea=erase(r['root'],r['prefix'])
        assert b.replay(b.ST[r['root']],ea,11)==b.ST[ep]
        r['erased_depth']=len(ea);r['es']=es;r['ea']=ea;r['ps']=s
    roots=sorted({r['root'] for r in rows});ridx={root:i for i,root in enumerate(roots)}
    N=len(b.ST); ix=np.flatnonzero(b.T.ravel()>=0); rid=ix//b.A; col=b.T.ravel()[ix]
    goal=b.L==2
    for arm,ckpt in [('common','common'),('ordinary','ordinary-then-ordinary'),('adaptive','adaptive-full-norm-then-ordinary')]:
        p=b.Policy(seed);npz=P/f'seed{seed}-{ckpt}.npz'
        with np.load(npz) as z:p.w=[z[f'w{i}'] for i in range(4)]
        prob=np.concatenate([p.probs(np.arange(i,min(i+8192,N))) for i in range(0,N,8192)]).astype(np.float64)
        prob/=prob.sum(1,keepdims=True)
        pm=csr_matrix((prob.ravel()[ix],(rid,col)),shape=(N,N))
        V=np.empty((H+1,N));V[0]=goal
        for h in range(1,H+1):
            V[h]=pm@V[h-1];V[h,goal]=1
        # Keep only selected roots' occupancy, batched columns; stop upon goal.
        trans=pm.T.tocsr()
        for j in range(0,len(roots),8):
            these=roots[j:j+8];inds=[i for i,r in enumerate(rows) if r['root'] in these]
            ep=np.array([rows[i]['state'] for i in inds]); c=np.array([these.index(rows[i]['root']) for i in inds])
            occ=np.zeros((H+1,len(inds)))
            dist=np.zeros((N,len(these)));dist[these,np.arange(len(these))]=1
            for d in range(H+1):
                occ[d]=dist[ep,c]
                if d==H:break
                dist=trans@dist;dist[goal]=0.
            for k,i in enumerate(inds):
                r=rows[i]; dep=r['depth']; e=r['erased_depth']; s=r['state'];root=r['root']
                occd=float(occ[dep,k]); rootval=float(V[H,root]); q=float(V[H-dep,s])
                earlier=occ[:dep+1,k]
                live=earlier*V[H-np.arange(dep+1),s]
                oldp=float(np.prod(prob[r['ps'],r['prefix']]))
                epval=float(np.prod(prob[r['es'],r['ea']])) if e else 1.0
                assert oldp<=occd+1e-12 and epval<=occ[e,k]+1e-12
                assert occd*q<=rootval+1e-12 and live.max()<=rootval+1e-12
                r[arm]=dict(q=q,q_erased=float(V[H-e,s]),prefix=oldp,erased_prefix=epval,occ=occd,erased_occ=float(occ[e,k]),max_earlier_occ=float(earlier.max()),max_earlier_step=int(earlier.argmax()),union_occ_upper=float(min(1.,earlier.sum())),root_win=rootval,success_mass=occd*q,best_mass=float(live.max()),best_mass_step=int(live.argmax()),success_fraction=occd*q/max(rootval,1e-300),best_fraction=float(live.max())/max(rootval,1e-300),union_success_fraction_upper=float(min(1.,live.sum()/max(rootval,1e-300))))
        print(seed,arm,'done',flush=True)
    for r in rows:
        for k in ('es','ea','ps'):del r[k]
    return dict(seed=seed,rows=rows)
def main():
    start=time.monotonic()
    b.CAP=11;b.ST,b.T,b.L=b.graph(b.CAP);b.BANK,b.D,b.LOW=b.make_bank(b.ST,b.T,b.L,b.CAP);b.F=b.encode(b.ST)
    sha=hashlib.sha256(b.T.tobytes()).hexdigest()
    assert sha==json.loads((P/'bank.json').read_text())['transition_sha256']
    import multiprocessing as mp
    with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as pool:out=list(pool.map(worker,range(42,46)))
    (HERE/'results.json').write_text(json.dumps(dict(graph_sha=sha,elapsed=time.monotonic()-start,data=out),separators=(',',':')))
if __name__=='__main__':main()
