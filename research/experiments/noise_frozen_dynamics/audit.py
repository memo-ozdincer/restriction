import sys,json,hashlib
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'internal_compute_puzzle'))
import run
T=128

def distance(b,s):
    d={s:0}; queue=[s]
    for j in queue:
        for k in b.adj[j]:
            if k not in d:d[k]=d[j]+1;queue.append(k)
    return d

def trace(P,boards,seed):
    B=len(boards); nb,mask,x=run.pack(boards); rows=np.arange(B); C=len(P['out'])
    pos=np.array([b.root for b in boards]); valid=x[:,:,0,None]; rng=np.random.default_rng(seed)
    candidate=np.array([[p[0] for p in b.options[b.root]] for b in boards])
    true=np.array([run.true_next(b,b.root) for b in boards])
    for i,b in enumerate(boards): x[i,pos[i],2]=1
    alt=x.copy()
    dists=[]; both=[]
    for i,b in enumerate(boards):
        other=int(rng.choice([leaf for leaf in b.leaves if run.true_next(run.Board(b.adj,b.root,leaf,b.options,b.leaves,b.depth),b.root)!=true[i]]))
        alt[i,b.target,1]=0;alt[i,other,1]=1
        d=distance(b,b.target); e=distance(b,other);dists.append(d[b.root])
        both.append((d,e))
    h=np.zeros((B,x.shape[1],C),'f');a=h.copy();n=h.copy()
    bx=x@P['obs']+P['bias']; ba=alt@P['obs']+P['bias']
    r=[]; prev=h.copy(); prev2=h.copy()
    def step(h,bx):return np.tanh(h@P['self']+run.gather(h,nb,mask)@P['near']+bx)*valid
    def margin(h):
        logs=h[rows[:,None],candidate]@P['out']
        return logs[rows,true]-logs[rows,1-true]
    def prob(m):return 1/(1+np.exp(-np.clip(m,-80,80)))
    for t in range(1,T+1):
        h=step(h,bx);a=step(a,ba);n=step(n,bx)
        if t==6:
            for i,b in enumerate(boards):
                v=rng.normal(size=C).astype('f');v/=np.linalg.norm(v)
                n[i,b.target]+=v*np.linalg.norm(h[i,b.target]-a[i,b.target])
        m=margin(h); ma=margin(a); mn=margin(n)
        dif=np.linalg.norm(h-a,axis=2); ndif=np.linalg.norm(h-n,axis=2)
        vals={}
        for k in (0,2,4,6,8,10,12):
            g=[]; nn=[]
            for i,(d,e) in enumerate(both):
                for j,dist in d.items():
                    if min(dist,e[j])==k:g.append(float(dif[i,j]))
                    if dist==k:nn.append(float(ndif[i,j]))
            vals[str(k)]=[float(np.mean(g)) if g else None,float(np.mean(nn)) if nn else None]
        r.append(dict(tick=t,root=float(prob(m).mean()),margin=float(m.mean()),swap_margin=float((m-ma).mean()),
                      perturb_margin=float(np.abs(m-mn).mean()),d=vals,
                      delta=float(np.linalg.norm(h-prev)/np.sqrt(valid.sum()*C)),
                      delta2=float(np.linalg.norm(h-prev2)/np.sqrt(valid.sum()*C))))
        prev2=prev;prev=h.copy()
    return r

def full(P,boards):
    pos=np.array([b.root for b in boards]); B=len(boards); nb,mask,x0=run.pack(boards)
    out=np.ones((T,B)); rows=np.arange(B); true_paths=[[] for _ in boards]
    for k in range(boards[0].depth):
        x=x0.copy();x[rows,pos,2]=1;v=x[:,:,0,None]; bx=x@P['obs']+P['bias'];h=np.zeros((B,x.shape[1],len(P['out'])),'f')
        cand=np.array([[p[0] for p in b.options[int(j)]] for b,j in zip(boards,pos)])
        true=np.array([run.true_next(b,int(j)) for b,j in zip(boards,pos)])
        for t in range(T):
            h=np.tanh(h@P['self']+run.gather(h,nb,mask)@P['near']+bx)*v
            logits=h[rows[:,None],cand]@P['out']
            m=logits[rows,true]-logits[rows,1-true]
            out[t]*=1/(1+np.exp(-np.clip(m,-80,80)))
        for i,(b,j,a) in enumerate(zip(boards,pos,true)): true_paths[i].extend(b.options[int(j)][a])
        pos=np.array([b.options[int(j)][a][-1] for b,j,a in zip(boards,pos,true)])
    assert all(j==b.target for b,j in zip(boards,pos))
    assert all(run.explicit_replay(b,p) for b,p in zip(boards,true_paths))
    return out.mean(1).tolist()

def spectral(P):
    h=np.zeros(len(P['out'])); A=P['self'].astype('d'); B=P['near'].astype('d');off=P['obs'][0]+P['bias'];vals=[]
    for t in range(T):
        hn=np.tanh(h@(A+2*B)+off); D=np.diag(1-hn**2)
        rad=max(max(abs(np.linalg.eigvals((A+2*np.cos(k)*B)@D))) for k in np.linspace(0,np.pi,33))
        vals.append([float(rad),float(np.linalg.norm(hn-h))]);h=hn
    return vals

def main():
    src=root.parent/'internal_computation_panel/results/internal_compute_puzzle/results'
    src2=root.parent/'internal_computation_followup/results/internal_snapshot_exposure/results'
    files=[src/f'{m}-{s}.json' for m in ('fixed','hidden_noise','hidden_noise-switch','variable') for s in range(42,46)]+[src2/'same-42.json']
    banks={'long':run.bank(104391,64,2,4,6),'deep':run.bank(104392,64,3,3,4)}
    result={}
    for f in files:
        raw=json.loads(f.read_text());P={k:np.array(v,'f') for k,v in raw['weights'].items()}
        result[f.stem]={'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'spectral':spectral(P),'banks':{}}
        for name,boards in banks.items():
            result[f.stem]['banks'][name]={'full':full(P,boards),'trace':trace(P,boards,719)}
        print(f.stem,[(k,[round(x['full'][t-1],3) for t in (6,18,32,64,128)]) for k,x in result[f.stem]['banks'].items()],flush=True)
    (root/'results.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
if __name__=='__main__':main()
