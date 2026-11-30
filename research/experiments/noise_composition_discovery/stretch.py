"""Fresh frozen evaluation, including canonical alternating minimax games."""
import json,hashlib,time
from pathlib import Path
import numpy as np
import run
def bank(kind,size,n,seed):
    rng=np.random.default_rng(seed);rows=[]
    if kind=='irregular':
        for _ in range(n):
            ch=run.tree(leaves=size,rng=rng);x,y=run.tasks('minimax',rng,1,ch);rows.append((ch,x,y))
    elif kind=='alternating':
        ch=run.tree(depth=size);N=len(ch);levels=np.zeros(N,int)
        for i,(a,b) in enumerate(ch):
            if a>=0:levels[a]=levels[b]=levels[i]+1
        # Exact conditional draws using log probabilities, even for rare wins.
        C=3;choices=np.array([(a,b) for a in range(C) for b in range(C)])
        lp=np.full((N,C),-np.log(C));ws={}
        for i in range(N-1,-1,-1):
            a,b=ch[i]
            if a<0:continue
            k=levels[i]%2;o=run.op('minimax',k,*choices.T);logw=lp[a,choices[:,0]]+lp[b,choices[:,1]];ws[i]=(o,logw)
            for c in range(C):lp[i,c]=np.logaddexp.reduce(logw[o==c])
        vs=np.zeros((n,N),int);vs[:,0]=rng.integers(C,size=n);y=vs[:,0].copy()
        for i,(a,b) in enumerate(ch):
            if a<0:continue
            o,logw=ws[i]
            for c in range(C):
                ix=np.flatnonzero(vs[:,i]==c);ids=np.flatnonzero(o==c);q=np.exp(logw[ids]-lp[i,c]);q/=q.sum();sel=choices[rng.choice(ids,len(ix),p=q)];vs[ix,a]=sel[:,0];vs[ix,b]=sel[:,1]
        lf=ch[:,0]<0;x=np.zeros((n,N,5),'f');x[:,lf,:3]=np.eye(3)[vs[:,lf]];x[:,~lf,3:]=np.eye(2)[levels[~lf]%2]
        assert np.array_equal(y,run.label('minimax',vs,np.broadcast_to(levels%2,vs.shape),ch))
        rows=[(ch,x,y)]
    else:
        ch=run.tree(depth=size);x,y=run.tasks('minimax',rng,n,ch);rows=[(ch,x,y)]
    h=hashlib.sha256()
    for ch,x,y in rows:
        for a in (ch,x,y):h.update(a.tobytes())
    return rows,h.hexdigest()
def main():
    root=Path(__file__).resolve().parent
    specs=[('full',10,32,17101),('full',12,16,17102),('irregular',1024,32,17103),('alternating',10,32,17104)]
    banks={};meta={}
    for kind,size,n,seed in specs:
        name=f'{kind}-{size}';rows,h=bank(kind,size,n,seed);banks[name]=rows;meta[name]=dict(n=n,seed=seed,sha256=h)
    results=[]
    for f in sorted((root/'results').glob('minimax-*.json')):
        r=json.loads(f.read_text());w={k:np.array(v,'f') for k,v in r['weights'].items()};E={}
        for name,rows in banks.items():
            for mult in (2,4):
                pp=[];yy=[];cost=0
                for ch,x,y in rows:
                    T=mult*(run.depth(ch)+1)
                    for i in range(0,len(y),4):
                        p,_=run.forward(w,x[i:i+4],ch,T);pp.extend(p);cost+=len(p)*len(ch)*T
                    yy.extend(y)
                p=np.array(pp);y=np.array(yy);E[f'{name}-{mult}D']={'exact':float(p[np.arange(len(y)),y].mean()),'greedy':int((p.argmax(1)==y).sum()),'n':len(y),'node_ticks':cost,'labels':np.bincount(y,minlength=3).tolist()}
        results.append(dict(seed=r['seed'],mode=r['mode'],eval=E,sha256=hashlib.sha256(f.read_bytes()).hexdigest()));print(r['seed'],r['mode'],{k:round(v['exact'],4) for k,v in E.items()},flush=True)
    assert len(results)==6
    (root/'stretch.json').write_text(json.dumps(dict(meta=meta,results=results),indent=2)+'\n')
if __name__=='__main__':main()
