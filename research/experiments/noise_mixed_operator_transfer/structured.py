import run, numpy as np,json,sys,hashlib
from pathlib import Path
def graph():
    c=[(-1,-1)]*8
    for layer in range(12):
        p=8*layer
        for j in range(8):c.append((p+j,p+(j+1)%8))
    last=list(range(len(c)-8,len(c)))
    while len(last)>1:
        q=[]
        for a,b in zip(last[::2],last[1::2]):
            q.append(len(c));c.append((a,b))
        last=q
    c=np.array(c[::-1]);g=c[:,0]>=0;c[g]=len(c)-1-c[g]
    seen={0}
    for i in range(len(c)):
        if i in seen and c[i,0]>=0:seen.update(c[i])
    assert len(seen)==len(c)
    return c
def banks():
    c=graph();rng=np.random.default_rng(809600)
    x,y=run.tasks(c,rng,1024,'mixed',False)
    # Rejection balanced target bank, not used for training.
    pools=[[],[],[]];ys=[[],[],[]]
    for _ in range(1000):
        z,t=run.tasks(c,rng,256,'mixed',False)
        for k in range(3):
            ix=np.flatnonzero(t[:,0]==k)[:max(0,256-sum(len(a) for a in pools[k]))]
            if len(ix):pools[k].append(z[ix]);ys[k].append(t[ix])
        if all(sum(len(a) for a in q)==256 for q in pools):break
    xx=np.concatenate([a for q in pools for a in q]);yy=np.concatenate([a for q in ys for a in q])
    assert len(xx)==768
    return {'structured-dag-uniform':[(c,x,y)],'structured-dag-balanced':[(c,xx,yy)],'flip-structured-dag':[(c,*run.flip_pairs(c,rng,256))]}
if __name__=='__main__':
    b=banks();f=Path(sys.argv[1]);r=json.loads(f.read_text());w={k:np.array(v,'f') for k,v in r['weights'].items()};e=run.evaluate(w,b)
    o={k:r[k] for k in ('mode','seed','phase','qualified')};o['mixed']=r.get('mixed');o['eval']=e;o['source_sha256']=hashlib.sha256(f.read_bytes()).hexdigest()
    Path(sys.argv[2]).write_text(json.dumps(o)+'\n');print(f.name,[(k,v['greedy']/v['n']) for k,v in e.items()],flush=True)
