"""Independent parametric graph construction pilot, exact terminal predicate."""
from __future__ import annotations
import argparse, collections, hashlib, json, math, time
from pathlib import Path
import numpy as np

TRAIN=(5,10,15)
TEST=(20,25,30,40,55)
BINARY_INT=('+','-','*','%','//','min','max','xor','band')
CMP=('==','!=','<','<=','>','>=')
BINARY_BOOL=('and','or','xorbool')
ALL=('i','j','n')+tuple(range(-8,9))
CACHE={}
def inputs(n):
    if n not in CACHE:
        i,j=np.triu_indices(n,1)
        CACHE[n]=(i.astype(np.int64),j.astype(np.int64))
    return CACHE[n]

def audit(n, edges):
    """Exact graph predicate; bit-set adjacency, triangle and bipartition checks."""
    i,j=inputs(n)
    adj=[0]*n
    for a,b in zip(i[edges],j[edges]):
        a,b=int(a),int(b)
        adj[a]|=1<<b; adj[b]|=1<<a
    degree=[x.bit_count() for x in adj]
    if min(degree)*5<2*n:return False
    for a,neighbors in enumerate(adj):
        z=neighbors
        while z:
            b=(z&-z).bit_length()-1; z&=z-1
            if adj[b]&neighbors:return False
    color=[-1]*n;color[0]=0;queue=[0];odd=False
    for a in queue:
        z=adj[a]
        while z:
            b=(z&-z).bit_length()-1; z&=z-1
            if color[b]<0:color[b]=1-color[a];queue.append(b)
            elif color[b]==color[a]:odd=True
    return len(queue)==n and odd

def gp(rng,typ,depth):
    if typ=='I':
        if depth<=0 or rng.random()<.35:
            return ('v',ALL[int(rng.integers(len(ALL)))])
        op=rng.choice(BINARY_INT+('abs','neg','if'))
        if op=='abs' or op=='neg':return (str(op),gp(rng,'I',depth-1))
        if op=='if':return ('if',gp(rng,'B',depth-1),gp(rng,'I',depth-1),gp(rng,'I',depth-1))
        return (str(op),gp(rng,'I',depth-1),gp(rng,'I',depth-1))
    if depth<=1 or rng.random()<.70:
        return (str(rng.choice(CMP)),gp(rng,'I',max(depth-1,0)),gp(rng,'I',max(depth-1,0)))
    op=str(rng.choice(BINARY_BOOL+('not',)))
    return ('not',gp(rng,'B',depth-1)) if op=='not' else (op,gp(rng,'B',depth-1),gp(rng,'B',depth-1))

def interpret(t,env):
    op=t[0]
    if op=='v':return env[t[1]] if isinstance(t[1],str) else t[1]
    a=interpret(t[1],env)
    if op=='abs':return np.abs(a)
    if op=='neg':return -a
    if op=='not':return np.logical_not(a)
    b=interpret(t[2],env)
    if op=='if':return np.where(a,b,interpret(t[3],env))
    if op=='+':return np.clip(a+b,-100000,100000)
    if op=='-':return np.clip(a-b,-100000,100000)
    if op=='*':return np.clip(np.int64(a)*np.int64(b),-100000,100000)
    if op=='%':return np.remainder(a,np.where(b==0,1,b))
    if op=='//':return np.floor_divide(a,np.where(b==0,1,b))
    if op=='min':return np.minimum(a,b)
    if op=='max':return np.maximum(a,b)
    if op=='xor':return np.bitwise_xor(a,b)
    if op=='band':return np.bitwise_and(a,b)
    if op=='==':return a==b
    if op=='!=':return a!=b
    if op=='<':return a<b
    if op=='<=':return a<=b
    if op=='>':return a>b
    if op=='>=':return a>=b
    if op=='and':return np.logical_and(a,b)
    if op=='or':return np.logical_or(a,b)
    if op=='xorbool':return np.logical_xor(a,b)
    raise ValueError(op)
def edges(t,n):
    i,j=inputs(n)
    out=np.asarray(interpret(t,{'i':i,'j':j,'n':n}),dtype=bool)
    return np.broadcast_to(out,i.shape)

def nodes(t,typ='B',path=()):
    yield path,typ,t
    op=t[0]
    if op=='v':return
    if op=='if':tys=('B','I','I')
    elif op in CMP or op in BINARY_INT or op in ('abs','neg'):tys=('I',)*(len(t)-1)
    else:tys=('B',)*(len(t)-1)
    for ix,ct in enumerate(tys,1):yield from nodes(t[ix],ct,path+(ix,))
def replace(t,path,sub):
    if not path:return sub
    q=list(t);q[path[0]]=replace(q[path[0]],path[1:],sub);return tuple(q)
def mutate(t,rng):
    ns=list(nodes(t))
    p,ty,_=ns[int(rng.integers(len(ns)))]
    cand=replace(t,p,gp(rng,ty,int(rng.integers(0,4))))
    return cand if len(list(nodes(cand)))<=64 else t

def random_program(rng):return gp(rng,'B',int(rng.integers(1,5)))
def evalp(t,sizes):return [int(audit(n,edges(t,n))) for n in sizes]
def program_run(seed,method,bundles):
    rng=np.random.default_rng(seed)
    elites=[]; archive={}; best=None; best_score=-1; first=[None]*len(TRAIN)
    counts=np.zeros(len(TRAIN),np.int64); score_hist=collections.Counter()
    t0=time.monotonic()
    for k in range(bundles):
        if method=='random' or not elites or rng.random()<.25:
            t=random_program(rng)
        else:
            t=mutate(elites[int(rng.integers(len(elites)))][1],rng)
        hits=evalp(t,TRAIN);s=sum(hits);counts+=hits;score_hist[s]+=1
        for j,h in enumerate(hits):
            if h and first[j] is None:first[j]=k*len(TRAIN)+j+1
        if s>best_score:best_score=s;best=t
        if method=='evolution':
            # Select exact reward only; ties random independent of structure.
            if s>0 and t not in archive:
                archive[t]=s;elites.append((s,t))
                if len(elites)>64:
                    elites.sort(key=lambda x:x[0],reverse=True)
                    min_s=elites[-1][0];choices=[i for i,(v,_) in enumerate(elites) if v==min_s]
                    ix=choices[int(rng.integers(len(choices)))];elites.pop(ix)
    return dict(method=method,seed=seed,bundles=bundles,training_calls=bundles*len(TRAIN),
        train_hits=counts.tolist(),first_hits=first,score_hist=dict(score_hist),best_score=best_score,
        program=best,program_nodes=len(list(nodes(best))),train_replay=evalp(best,TRAIN),
        heldout=evalp(best,TEST),heldout_calls=len(TEST),elapsed=time.monotonic()-t0,
        unique_positive_programs=len(archive) if method=='evolution' else None)

# Direct sampler: shared normalized coordinates via generic bilinear grid;
# no modular/distance or mathematical invariant engineered features.
GRID=16
def direct_features(n):
    i,j=inputs(n)
    a=i/(n-1)*(GRID-1);b=j/(n-1)*(GRID-1)
    ai=np.floor(a).astype(int);bi=np.floor(b).astype(int)
    aw=a-ai;bw=b-bi
    cols=np.stack([ai*GRID+bi,np.minimum(ai+1,GRID-1)*GRID+bi,
                   ai*GRID+np.minimum(bi+1,GRID-1),
                   np.minimum(ai+1,GRID-1)*GRID+np.minimum(bi+1,GRID-1)],axis=1)
    weights=np.stack([(1-aw)*(1-bw),aw*(1-bw),(1-aw)*bw,aw*bw],axis=1)
    return cols,weights
def direct_run(seed,bundles,batch=128):
    rng=np.random.default_rng(seed);theta=np.zeros(GRID*GRID);m=theta.copy();v=theta.copy()
    counts=np.zeros(len(TRAIN),np.int64);first=[None]*len(TRAIN);steps=0
    t0=time.monotonic(); hist=collections.Counter();t=0
    features={n:direct_features(n) for n in TRAIN+TEST}
    while t<bundles:
        b=min(batch,bundles-t);gs=[];rewards=[];hitmat=np.zeros((b,len(TRAIN)),dtype=int)
        for ix,n in enumerate(TRAIN):
            cols,ws=features[n]; p=1/(1+np.exp(-np.sum(theta[cols]*ws,axis=1)))
            es=rng.random((b,len(p)))<p
            hitmat[:,ix]=[audit(n,e) for e in es]
            counts[ix]+=int(hitmat[:,ix].sum())
            if first[ix] is None and hitmat[:,ix].any():first[ix]=(t+int(np.flatnonzero(hitmat[:,ix])[0]))*len(TRAIN)+ix+1
            gs.append((cols,ws,es-p))
        r=hitmat.sum(axis=1);hist.update(map(int,r))
        if np.any(r!=r[0]):
            adv=(r-r.mean())/(r.std()+1e-8); g=np.zeros_like(theta)
            for cols,ws,gx in gs:
                x=(gx*adv[:,None]).mean(axis=0)
                np.add.at(g,cols.ravel(),(x[:,None]*ws).ravel())
            steps+=1;m=.9*m+.1*g;v=.999*v+.001*g*g
            theta+=.03*m/(1-.9**steps)/(np.sqrt(v/(1-.999**steps))+1e-8)
            np.clip(theta,-12,12,out=theta)
        t+=b
    er=np.random.default_rng(seed+100000)
    held=[];train_eval=[]
    for n in TRAIN+TEST:
        col,w=features[n];p=1/(1+np.exp(-np.sum(theta[col]*w,axis=1)))
        a=sum(audit(n,e) for e in er.random((128,len(p)))<p)
        (train_eval if n in TRAIN else held).append(a)
    return dict(method='direct',seed=seed,bundles=bundles,training_calls=bundles*len(TRAIN),
        train_hits=counts.tolist(),first_hits=first,score_hist=dict(hist),best_score=max(hist),
        frozen_train_hits=train_eval,heldout=held,heldout_calls=128*len(TEST),
        extra_train_eval_calls=128*len(TRAIN),updates=steps,weights=theta.tolist(),elapsed=time.monotonic()-t0)

def tests():
    # Only evaluator test: known graph feasible, never provided to learners.
    for n in TRAIN+TEST:
        i,j=inputs(n);res=(j-i)%5
        assert audit(n,(res==1)|(res==4))
        assert not audit(n,np.ones(len(i),bool))
        assert not audit(n,np.zeros(len(i),bool))
        assert not audit(n,(i%2)!=(j%2))
    r=np.random.default_rng(87)
    for _ in range(100):
        t=random_program(r);a=edges(t,10)
        assert a.shape==(45,) and a.dtype==bool
        assert edges(mutate(t,r),10).shape==(45,)
    # Independent brute triangles + graph bipartition crosscheck on small random.
    import itertools
    for n in (5,10):
        i,j=inputs(n)
        for _ in range(50):
            a=r.random(len(i))<.3
            g=np.zeros((n,n),bool);g[i,j]=a;g[j,i]=a
            tri=any(g[x,y] and g[x,z] and g[y,z] for x,y,z in itertools.combinations(range(n),3))
            dist=np.eye(n,dtype=bool)|g
            for k in range(n):dist|=dist[:,k,None]&dist[None,k,:]
            bip=any(all(bool((b>>int(x))&1)!=bool((b>>int(y))&1) for x,y in zip(i[a],j[a])) for b in range(1<<n))
            assert audit(n,a)==(not tri and bool(dist.all()) and not bip and int(g.sum(axis=1).min())*5>=2*n)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--bundles',type=int,default=12288);ap.add_argument('--workers',type=int,default=4);p=ap.parse_args()
    tests()
    from concurrent.futures import ProcessPoolExecutor, as_completed
    rows=[]
    with ProcessPoolExecutor(max_workers=p.workers) as ex:
        fs=[ex.submit(program_run,s,m,p.bundles) for s in (42,43,44) for m in ('random','evolution')]+[ex.submit(direct_run,s,p.bundles) for s in (42,43,44)]
        for f in as_completed(fs):
            x=f.result();rows.append(x);print(x['method'],x['seed'],x['best_score'],x['train_hits'],x['heldout'],x.get('program'),flush=True)
    out=Path(__file__).with_name('results.json')
    out.write_text(json.dumps(dict(train=TRAIN,heldout=TEST,bundles=p.bundles,rows=rows,source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()),indent=2))
