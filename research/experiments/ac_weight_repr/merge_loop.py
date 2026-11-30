import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import argparse,sys,json,time,hashlib,copy
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.sparse import csr_matrix
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'native' if (HERE/'native').exists() else HERE.parent/'ac_barriers'))
import run as base
import graph
SEEDS=(42,43,44,45); CONT=(20261130,20261201)
MODES=('full','full_reset','half_serial_reset','isolated_reset','periodic_reset')
H=64; STEPS=900; INTERVAL=100; GROUP=32
def setup():
    global ST,T,L,F,BANK,D,LOW,N,LEGAL,COLS,PTR,G,SETS,CHECKPOINTS
    ST,T,L=graph.graph(11);BANK,D,LOW=graph.make_bank(ST,T,L,11)
    F=base.encode(ST);N=len(ST);LEGAL=T>=0;COLS=T[LEGAL];PTR=np.r_[0,np.cumsum(LEGAL.sum(1))];G=L==2
    base.ST,base.T,base.L,base.F,base.BANK,base.LOW,base.CAP=ST,T,L,F,BANK,LOW,11
    CHECKPOINTS=HERE/'checkpoints' if (HERE/'checkpoints').exists() else HERE.parent/'ac_barriers'/'results'
    bank=json.loads((CHECKPOINTS/'bank.json').read_text())
    assert hashlib.sha256(T.tobytes()).hexdigest()==bank['transition_sha256']
    reps={r['root']:r for r in BANK if r['label']=='barrier'}
    canon={graph.canon(ST[i]):r['split'] for i,r in reps.items()}
    variants=np.flatnonzero((L==10)&(LOW<0));assert len(variants)==400
    SETS={f'{s}_{l}':np.array([r['root'] for r in BANK if r['split']==s and r['label']==l]) for s in ('train','test') for l in ('barrier','control','moderate')}
    SETS['all400']=variants; SETS['nonrep387']=np.array([i for i in variants if i not in reps])
    for s in ('train','test'):
        SETS[f'{s}_canonical_variants']=np.array([i for i in variants if canon[graph.canon(ST[i])]==s])
        SETS[f'{s}_canonical_nonrep']=np.array([i for i in SETS[f'{s}_canonical_variants'] if i not in reps])
    assert len(SETS['nonrep387'])==387
def init(seed):
    p=base.Policy(seed)
    with np.load(CHECKPOINTS/f'seed{seed}-common.npz') as z:p.w=[z[f'w{i}'].copy() for i in range(4)]
    reset(p);return p
def reset(p):
    p.m=[np.zeros_like(w) for w in p.w];p.v=[np.zeros_like(w) for w in p.w];p.n=0
def means(a,b):
    p=copy.deepcopy(a);p.w=[((x+y)*.5).astype(np.float32) for x,y in zip(a.w,b.w)];reset(p);return p
def update(p,rolls):
    ss=np.concatenate([r['S'] for r in rolls],axis=1);aa=np.concatenate([r['AC'] for r in rolls],axis=1);rw=np.concatenate([r['R'] for r in rolls],axis=1)
    ret=np.cumsum(rw[::-1],axis=0)[::-1];adv=np.zeros_like(ret)
    for i in range(0,ss.shape[1],GROUP):
        sl=slice(i,i+GROUP);v=ret[:,sl];adv[:,sl]=v-v.mean(1,keepdims=True)
    active=ss>=0
    return int(p.train(ss[active],aa[active],adv[active]))
def roll(p,rr,rng):
    roots=np.repeat(rr,GROUP).astype(np.int32)
    return base.rollout([p],roots,roots.copy(),[[]]*len(roots),H,rng,label='ordinary')
def probs(p):
    q=np.concatenate([p.probs(np.arange(i,min(i+8192,N))) for i in range(0,N,8192)]).astype(np.float64)
    return q/q.sum(1,keepdims=True)
def exact(q):
    v=np.stack((G,LOW>=0),axis=1).astype(float);mat=csr_matrix((q[LEGAL],COLS,PTR),shape=(N,N))
    for h in range(H):
        v=mat@v;v[G,0]=1;v[LOW>=0,1]=1
    return dict(groups={k:dict(success=float(v[x,0].mean()),entry=float(v[x,1].mean()),n=len(x)) for k,x in SETS.items()},
                roots=[dict(root=int(i),success=float(v[i,0]),entry=float(v[i,1])) for i in np.unique(np.concatenate(list(SETS.values())))])
def score(a):
    q=a['groups'];return .25*q['train_barrier']['success']+.25*q['train_control']['success']+.5*q['train_moderate']['success']
def worker(arg):
    seed,cont,mode,out=arg;tic=time.time()
    a=init(seed);b=init(seed);assert a.digest()==b.digest()
    initial_hash=a.digest()
    hard= [r['root'] for r in BANK if r['split']=='train' and r['label']!='moderate'];moderate=[r['root'] for r in BANK if r['split']=='train' and r['label']=='moderate']
    counters=dict(padded=0,active=0,wins=0,verified_moves=0,updates=0,merges=0,resets=0);logs=[]
    def count(r):
        counters['padded']+=H*len(r['won']);counters['active']+=r['calls'];counters['wins']+=int(r['won'].sum());counters['verified_moves']+=r['replay_moves']
    for u in range(STEPS):
        task_rng=np.random.default_rng([seed,cont,u,0])
        hs=task_rng.choice(hard,4);ms=task_rng.choice(moderate,4)
        groups=(np.r_[hs[:2],ms[:2]],np.r_[hs[2:],ms[2:]])
        rng0=np.random.default_rng([seed,cont,u,1]);rng1=np.random.default_rng([seed,cont,u,2])
        ra=roll(a,groups[0],rng0);count(ra)
        if mode.startswith('full'):
            rb=roll(a,groups[1],rng1);count(rb);counters['updates']+=update(a,[ra,rb])
        elif mode=='half_serial_reset':
            counters['updates']+=update(a,[ra]);rb=roll(a,groups[1],rng1);count(rb);counters['updates']+=update(a,[rb])
        else:
            rb=roll(b,groups[1],rng1);count(rb);counters['updates']+=update(a,[ra])+update(b,[rb])
        if (u+1)%INTERVAL==0:
            if mode=='periodic_reset':
                a=means(a,b);b=copy.deepcopy(a);counters['merges']+=1;counters['resets']+=2
            elif mode!='full':
                reset(a);counters['resets']+=1
                if mode=='isolated_reset':reset(b);counters['resets']+=1
            logs.append(dict(update=u+1,**counters))
    assert counters['padded']==STEPS*8*GROUP*H
    evalu={}
    p=probs(a);evalu['central' if mode=='periodic_reset' else 'a']=exact(p)
    path=Path(out)
    if mode=='isolated_reset':
        q=probs(b);evalu['b']=exact(q);mid=means(a,b)
        evalu['weight_mean']=exact(probs(mid));evalu['prob_mean']=exact((p+q)*.5)
        geo=np.sqrt(p*q);geo/=geo.sum(1,keepdims=True);evalu['logit_mean']=exact(geo)
        evalu['train_selected']='a' if score(evalu['a'])>=score(evalu['b']) else 'b'
        b.save(path/f'{seed}-{cont}-{mode}-b.npz');mid.save(path/f'{seed}-{cont}-{mode}-mid.npz')
    if mode=='periodic_reset':assert all(np.array_equal(x,y) for x,y in zip(a.w,b.w))
    a.save(path/f'{seed}-{cont}-{mode}-a.npz')
    row=dict(seed=seed,continuation=cont,mode=mode,counters=counters,logs=logs,evalu=evalu,initial_hash=initial_hash,elapsed=time.time()-tic)
    (path/f'{seed}-{cont}-{mode}.json').write_text(json.dumps(row,indent=2))
    print(seed,cont,mode,counters['wins'],round(row['elapsed'],2),flush=True)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',required=True);ap.add_argument('--workers',type=int,default=40);ap.add_argument('--smoke',action='store_true');args=ap.parse_args()
    global STEPS,INTERVAL;setup();out=Path(args.out);out.mkdir(exist_ok=True,parents=True)
    if args.smoke: STEPS=2;INTERVAL=1;tasks=[(42,CONT[0],m,out) for m in MODES]
    else:tasks=[(s,c,m,out) for s in SEEDS for c in CONT for m in MODES]
    (out/'metadata.json').write_text(json.dumps(dict(steps=STEPS,H=H,groups=8,group=GROUP,interval=INTERVAL,sets={k:v.tolist() for k,v in SETS.items()},sha=hashlib.sha256(T.tobytes()).hexdigest(),seeds=SEEDS,continuations=CONT,modes=MODES),indent=2))
    if args.workers==1:
        for t in tasks:worker(t)
    else:
        import multiprocessing as mp
        with ProcessPoolExecutor(args.workers,mp_context=mp.get_context('fork')) as ex:list(ex.map(worker,tasks))
if __name__=='__main__':main()
