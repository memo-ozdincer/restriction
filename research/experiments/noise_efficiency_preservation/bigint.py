"""Frozen readout at fixed 2w/4w ticks; arbitrary-width Python integer verification."""
import argparse,concurrent.futures,hashlib,json,time
from pathlib import Path
import numpy as np
import base,prior as run

SPECS=(('random',64),('balanced',64),('propagate',32))
WIDTHS=(64,128,256)

def make_bank(width,kind,n,seed):
    rng=np.random.default_rng(seed)
    a=rng.integers(2,size=(n,width),dtype=np.int64)
    b=rng.integers(2,size=(n,width),dtype=np.int64)
    cin=rng.integers(2,size=n,dtype=np.int64)
    if kind!='random':
        lag=rng.integers(width+1,size=n) if kind=='balanced' else np.full(n,width)
        target=rng.integers(2,size=n)
        for i,k in enumerate(lag):
            if k:b[i,width-k:]=1-a[i,width-k:]
            if k==width:cin[i]=target[i]
            else:a[i,width-1-k]=b[i,width-1-k]=target[i]
    x=np.zeros((n,width+1,4),'f')
    x[:,1:,0]=a;x[:,1:,1]=b;x[:,0,2]=1;x[:,0,3]=cin
    sums=[sum(int(t)<<i for i,t in enumerate(aa))+sum(int(t)<<i for i,t in enumerate(bb))+int(c)
          for aa,bb,c in zip(a,b,cin)]
    y=np.array([[(s>>i)&1 for i in range(width+1)] for s in sums],dtype=np.int64)
    assert all(base.scalar_value(row)==s for row,s in zip(x,sums))
    if kind!='random':assert np.array_equal(y[:,-1],target)
    u=np.random.default_rng(seed+45678).random(y.shape)
    sha=hashlib.sha256(x.tobytes()+y.tobytes()).hexdigest()
    return x,y,sums,u,sha

def unroll(w,x,ticks):
    B,N,_=x.shape;C=len(w['sum']);h=np.zeros((B,N,C),'f')
    bx=x@w['obs']+w['bias'];near=np.zeros_like(h)
    for i in range(1,max(ticks)+1):
        near[:,1:]=h[:,:-1]
        h=np.tanh(h@w['self']+near@w['near']+bx)
        if i in ticks:
            logits=np.concatenate([h[:,1:]@w['sum']+w['sum_b'][0],(h[:,-1]@w['carry']+w['carry_b'][0])[:,None]],1)
            yield i,base.sigmoid(logits)

def score(p,x,y,sums,u):
    q=np.where(y,p,1-p).astype(np.float64);sample=(u<p);greedy=(p>.5)
    ss=[sum(int(b)<<i for i,b in enumerate(row)) for row in sample]
    gg=[sum(int(b)<<i for i,b in enumerate(row)) for row in greedy]
    w=[a==b for a,b in zip(ss,sums)];g=[a==b for a,b in zip(gg,sums)]
    assert w==[base.verify(a,b) for a,b in zip(x,sample)]
    assert g==[base.verify(a,b) for a,b in zip(x,greedy)]
    return dict(n=len(x),exact=float(np.prod(q,1).mean()),sampled=int(sum(w)),greedy=int(sum(g)),
                mean_bit_accuracy=float(q.mean()),carry_exact=float(q[:,-1].mean()),
                worst_bit=float(q.mean(0).min()),per_bit_exact=q.mean(0).tolist())

def one_policy(args):
    file,width=args
    rec=json.loads(Path(file).read_text());w={k:np.array(v,'f') for k,v in rec['weights'].items()}
    banks=[make_bank(width,kind,n,98000+width+1000*j) for j,(kind,n) in enumerate(SPECS)]
    x=np.concatenate([a[0] for a in banks],0);out={}
    t0=time.monotonic()
    for tick,p in unroll(w,x,(2*width,4*width)):
        offset=0;out[str(tick)]={}
        for (kind,n),(xx,yy,ss,u,sha) in zip(SPECS,banks):
            z=score(p[offset:offset+n],xx,yy,ss,u);z['bank_sha256']=sha
            out[str(tick)][kind]=z;offset+=n
    key=f"{rec['config']['mode']}-{rec['config']['stream']}"
    ans=dict(policy=key,width=width,source_sha256=hashlib.sha256(Path(file).read_bytes()).hexdigest(),
             actual_node_ticks=4*width*len(x)*(width+1),seconds=time.monotonic()-t0,eval=out)
    print(key,width,round(ans['seconds'],2),{t:round(v['random']['exact'],6) for t,v in out.items()},flush=True)
    return ans

def main():
    p=argparse.ArgumentParser();p.add_argument('directory');p.add_argument('--workers',type=int,default=4);p.add_argument('--out',required=True);a=p.parse_args()
    directory=Path(a.directory);files=sorted(directory.glob('*.json'));files=[f for f in files if f.name!='summary.json']
    assert len(files)==12
    args=[(str(f),w) for w in WIDTHS for f in files]
    with concurrent.futures.ProcessPoolExecutor(max_workers=a.workers) as pool:rows=list(pool.map(one_policy,args))
    groups={}
    for r in rows:
        key=(r['width'],r['policy']);assert key not in groups;groups[key]=r
    for width in WIDTHS:
        group=[groups[width,f'{m}-{j}'] for m in run.MODES for j in run.STREAMS]
        assert len({r['actual_node_ticks'] for r in group})==1
        for tick in (2*width,4*width):
            for kind,n in SPECS:
                assert len({r['eval'][str(tick)][kind]['bank_sha256'] for r in group})==1
    Path(a.out).write_text(json.dumps(dict(widths=list(WIDTHS),specs=SPECS,rows=rows),indent=2)+'\n')
if __name__=='__main__':main()
