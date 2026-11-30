#!/usr/bin/env python3
"""Noiseless frozen extension to deeper and independently irregular NAND trees."""
import hashlib,json,time
from pathlib import Path
import numpy as np
import run
ROOT=Path(__file__).resolve().parent
SOURCE=ROOT.parent/'noise_generalization_panel/results/noise_nand_tree/results'

def irregular(rng,leaves):
    nodes=[]
    def build(n):
        k=len(nodes);nodes.append([-1,-1])
        if n>1:
            split=int(rng.integers(1,n));a=build(split);b=build(n-split);nodes[k]=[a,b]
        return k
    build(leaves);return np.asarray(nodes,dtype=np.int64)

def depth(ch):
    def visit(i):
        a,b=ch[i]
        return 0 if a<0 else 1+max(visit(int(a)),visit(int(b)))
    return visit(0)

def exact_recursive(x,ch):
    # Independently evaluates the original nested expression as a recursion,
    # rather than the vectorized reverse-topological pass used for generation.
    def visit(i):
        a,b=ch[i]
        if a<0:return bool(x[i,1])
        return not (visit(int(a)) and visit(int(b)))
    return int(visit(0))

def balanced_bank(rng,ch,n,labels):
    N=len(ch);leaf=ch[:,0]<0;bits=np.zeros((n,N),np.int64);waiting=np.arange(n)
    while len(waiting):
        cand=rng.integers(2,size=(len(waiting),N));ok=run.truth(cand,ch)==labels[waiting];bits[waiting[ok]]=cand[ok];waiting=waiting[~ok]
    x=np.zeros((n,N,3),'f');x[:,leaf,0]=1-bits[:,leaf];x[:,leaf,1]=bits[:,leaf];x[:,~leaf,2]=1
    assert np.array_equal(labels,np.array([exact_recursive(row,ch) for row in x]))
    assert np.array_equal(labels,np.array([run.verify(row,ch) for row in x]))
    return x

def bank(kind,n,seed,size):
    rng=np.random.default_rng(seed);labels=np.arange(n)%2;rng.shuffle(labels);u=rng.random(n);rows=[]
    if kind=='full':
        ch=run.topology(size,'full');x=balanced_bank(rng,ch,n,labels);rows=[(ch,x,labels,u,size)]
    else:
        for j,y in enumerate(labels):
            ch=irregular(rng,size);d=depth(ch)
            assert d>int(np.log2(size)) # all samples nonregular, given fixed seed
            x=balanced_bank(rng,ch,1,np.array([y]));rows.append((ch,x,np.array([y]),u[j:j+1],d))
    h=hashlib.sha256()
    for ch,x,y,u,d in rows:
        for a in (ch,x,y,u):h.update(a.tobytes())
    return rows,h.hexdigest()

def unroll(w,x,ch,ts):
    B,N,_=x.shape;C=len(w['out']);h=np.zeros((B,N,C),'f');bx=x@w['obs']+w['bias'];idx=np.flatnonzero(ch[:,0]>=0);a,b=ch[idx].T;out={}
    for t in range(1,max(ts)+1):
        near=np.zeros_like(h);near[:,idx]=h[:,a]+h[:,b]
        h=np.tanh(h@w['self']+near@w['near']+bx)
        if t in ts:out[t]=run.sigmoid(h[:,0]@w['out']+w['ob'][0])
    return out

def evaluate(w,rows):
    vals={k:[] for k in ('native6','2D+2','4D+4')};sc={k:0 for k in vals};gc={k:0 for k in vals};ticks={k:0 for k in vals};node_ticks=0
    for ch,x,y,u,d in rows:
        times={'native6':6,'2D+2':2*d+2,'4D+4':4*d+4};n=len(x)
        for i in range(0,n,4):
            xs=x[i:i+4];ys=y[i:i+4];us=u[i:i+4];out=unroll(w,xs,ch,set(times.values()));node_ticks+=len(xs)*len(ch)*max(times.values())
            for k,t in times.items():
                p=out[t];vals[k].extend(np.where(ys,p,1-p).tolist());sc[k]+=int(((us<p)==ys).sum());gc[k]+=int(((p>.5)==ys).sum());ticks[k]+=len(xs)*t
    return {k:{'n':len(vals[k]),'exact':float(np.mean(vals[k])),'sampled':sc[k],'greedy':gc[k],'logical_inference_ticks':ticks[k]} for k in vals},node_ticks

def main():
    specs=[('full',10,32,70101),('full',12,32,70102),('irregular',64,64,70103),('irregular',256,64,70104)]
    banks={};meta={}
    for kind,size,n,seed in specs:
        rows,sha=bank(kind,n,seed,size);name=f'{kind}-{size}';banks[name]=rows;dep=[r[-1] for r in rows]
        meta[name]={'seed':seed,'boards':n,'bank_sha256':sha,'depth_min':min(dep),'depth_max':max(dep)}
    files=sorted(f for f in SOURCE.glob('*.json') if f.name!='summary.json');assert len(files)==16
    outputs=[]
    for f in files:
        start=time.monotonic();r=json.loads(f.read_text());w={k:np.asarray(v,dtype='f') for k,v in r['weights'].items()};ev={};cost=0
        # Verify optimized unrolling vs original on tiny board, no semantic changes.
        x,y,ch=run.tasks(np.random.default_rng(7),4,3,'full');assert np.array_equal(unroll(w,x,ch,{6})[6],run.forward(w,x,ch,6)[0])
        for name,rows in banks.items():ev[name],nc=evaluate(w,rows);cost+=nc
        outputs.append({'policy':f.stem,'seed':r['seed'],'mode':r['mode'],'source_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'eval':ev,'actual_node_ticks':cost,'seconds':time.monotonic()-start})
        print(f.stem,{k:round(v['2D+2']['exact'],4) for k,v in ev.items()},flush=True)
    assert len({r['actual_node_ticks'] for r in outputs})==1
    (ROOT/'frozen_stretch.json').write_text(json.dumps({'bank_meta':meta,'rows':outputs},indent=2)+'\n')
if __name__=='__main__':main()
