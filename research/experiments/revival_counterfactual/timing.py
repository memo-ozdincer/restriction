import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,hashlib,json,time,copy,argparse
from pathlib import Path
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.sparse import csr_matrix
HERE=Path(__file__).resolve().parent
SRC=HERE.parent/'revival_ac'
if (HERE/'train.py').exists():SRC=HERE
sys.path.insert(0,str(SRC))
import train as b
H=64; P=(SRC/'results')
ARMS=['ordinary','early-suffix','early-full','late-suffix','late-full']
def bank(seed):
    x=json.loads((P/f'fixed_bank_seed{seed}.json').read_text())
    rows=x['rows']; roots={t['root'] for t in b.BANK if t['split']=='train'};out=defaultdict(list)
    for r in rows:
        assert r['root'] in roots
        assert b.replay(b.ST[r['root']],r['prefix'],11)==b.ST[r['state']]
        assert b.length(b.replay(b.ST[r['root']],r['failed_path'],11))!=2
        out[r['root']].append(r)
    return out,rows,x['source_calls']
def phase(p,seed,blocks,mode,arc):
    totals=defaultdict(int);tested=set();repaired=set()
    rr=np.random.default_rng(seed+811913); sel=np.random.default_rng(seed+903913)
    hard=[t['root'] for t in b.BANK if t['split']=='train' and t['label']!='moderate']
    md=[t['root'] for t in b.BANK if t['split']=='train' and t['label']=='moderate']
    # Same block-local tasks and reset selection for all arms & times.
    for u in range(blocks):
        t=np.random.default_rng(seed*100003+600+u)
        grp=t.choice(hard,4).tolist()+t.choice(md,4).tolist();roots=np.repeat(grp,32).astype(np.int32)
        starts=roots.copy();prefix=[[] for _ in roots];bmask=np.zeros(len(roots),bool)
        if mode!='ordinary':
            for g in (0,1,4,5):
                root=grp[g]
                if arc[root]:
                    r=arc[root][int(sel.integers(len(arc[root])))];s=slice(g*32,(g+1)*32)
                    starts[s]=r['state'];prefix[s]=[r['prefix']]*32;bmask[s]=True
                    totals['branch_groups']+=1;totals['prefix_moves']+=len(r['prefix'])*32
        r=b.rollout([p],roots,starts,prefix,H,rr)
        S,A,rew=r['S'],r['AC'],r['R'];active=S>=0
        adv=np.zeros_like(rew);ret=np.cumsum(rew[::-1],axis=0)[::-1]
        for g in range(8):
            sl=slice(g*32,(g+1)*32);v=ret[:,sl];adv[:,sl]=v-v.mean(axis=1,keepdims=True)
            if bmask[g*32]:
                k=(int(roots[g*32]),int(starts[g*32]),len(prefix[g*32]))
                tested.add(k);n=int(r['won'][sl].sum());totals['mixed_branch_groups']+=int(0<n<32)
                if n:repaired.add(k)
        if mode=='full':
            ps=[];pa=[];pw=[]
            for i in np.flatnonzero(r['won']&bmask):
                v=float(adv[0,i]);s=int(roots[i])
                if v<=0:continue
                for a in prefix[i]:ps.append(s);pa.append(a);pw.append(v);s=int(b.T[s,a]);assert s>=0
                assert s==starts[i]
            totals['prefix_gradient_tokens']+=len(ps)
            updated,_=p.train_full(S[active],A[active],adv[active],np.array(ps,np.int32),np.array(pa,np.int8),np.array(pw,np.float32),True)
        else:updated=p.train(S[active],A[active],adv[active])
        totals['updates']+=int(updated);totals['calls']+=r['calls'];totals['padded']+=H*len(roots)
        totals['wins']+=int(r['won'].sum());totals['branch_wins']+=int((r['won']&bmask).sum());totals['replay_moves']+=r['replay_moves']
    totals['unique_tested']=len(tested);totals['unique_repaired']=len(repaired)
    return dict(totals)
def evaluation(p,rows):
    n=len(b.ST);idx=np.flatnonzero(b.T.ravel()>=0);row=idx//b.A;col=b.T.ravel()[idx];goal=b.L==2
    prob=np.concatenate([p.probs(np.arange(i,min(i+8192,n))) for i in range(0,n,8192)]).astype(float);prob/=prob.sum(1,keepdims=True)
    pm=csr_matrix((prob.ravel()[idx],(row,col)),shape=(n,n));val=goal.astype(float);qs=np.zeros(len(rows))
    for h in range(1,H+1):
        val=pm@val;val[goal]=1
        for i,r in enumerate(rows):
            if H-r['depth']==h:qs[i]=val[r['state']]
    initial=[i for i,r in enumerate(rows) if not r['eval']['first']['wins']]
    targets=[t for t in b.BANK if t['split']=='test']
    return dict(root=[dict(root=t['root'],label=t['label'],q=float(val[t['root']])) for t in targets],initial_zero_mean_q=float(qs[initial].mean()),initial_zero_q_ge_01=int((qs[initial]>=.1).sum()),all_mean_q=float(qs.mean()),q=qs.tolist())
def worker(arg):
    seed,blocks,out,local_smoke=arg
    p=b.Policy(seed);ar=b.Reservoir()
    b.phase(p,ar,seed,0,600,'ordinary',H)
    old=b.Policy(seed)
    with np.load(P/f'seed{seed}-common.npz') as z:old.w=[z[f'w{i}'] for i in range(4)]
    if not local_smoke:
        for x,y in zip(old.w,p.w):assert np.array_equal(x,y)
    else:assert blocks==1
    arc,rows,source_calls=bank(seed);res=dict(seed=seed,blocks=blocks,source_calls=source_calls,common=evaluation(p,rows),fork=p.digest(),arms={})
    for name in ARMS:
        clone=copy.deepcopy(p);rec=[]
        schedule={'ordinary':('ordinary','ordinary','ordinary'),'early-suffix':('suffix','ordinary','ordinary'),'early-full':('full','ordinary','ordinary'),'late-suffix':('ordinary','suffix','ordinary'),'late-full':('ordinary','full','ordinary')}[name]
        for block,mode in enumerate(schedule):
            totals=phase(clone,seed,blocks,mode,arc)
            q=evaluation(clone,rows);rec.append(dict(mode=mode,totals=totals,eval=q,digest=clone.digest()))
            clone.save(out/f'seed{seed}-{name}-block{block+1}.npz')
        res['arms'][name]=rec
        (out/f'seed{seed}.json').write_text(json.dumps(res,indent=2))
        print(seed,name,flush=True)
def main():
    a=argparse.ArgumentParser();a.add_argument('--out',type=Path,required=True);a.add_argument('--blocks',type=int,default=300);a.add_argument('--seeds',nargs='+',type=int,default=[42,43,44,45]);a.add_argument('--local-smoke',action='store_true');args=a.parse_args();args.out.mkdir(exist_ok=True)
    b.CAP=11;b.ST,b.T,b.L=b.graph(b.CAP);b.BANK,b.D,b.LOW=b.make_bank(b.ST,b.T,b.L,b.CAP);b.F=b.encode(b.ST)
    assert hashlib.sha256(b.T.tobytes()).hexdigest()==json.loads((P/'bank.json').read_text())['transition_sha256']
    import multiprocessing as mp
    with ProcessPoolExecutor(len(args.seeds),mp_context=mp.get_context('fork')) as pool:list(pool.map(worker,[(s,args.blocks,args.out,args.local_smoke) for s in args.seeds]))
if __name__=='__main__':main()
