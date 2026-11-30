import argparse,hashlib,json,time
from pathlib import Path
import numpy as np
import trainer as tr,cells,mixed_bank as mb
M='mixed_min_rps'
def nand_banks():
    # Same native/deeper tree distributions as prior capacity protocol.
    out={}
    for kind,size,n in [('full',3,128),('full',5,128),('full',8,128),('irregular',64,64),('irregular',256,64)]:
        rng=np.random.default_rng(90600+size);rows=[]
        for _ in range(n if kind=='irregular' else 1):
            ch=tr.tree(leaves=size,rng=rng) if kind=='irregular' else tr.tree(depth=size)
            x,y=tr.tasks('nand',rng,1 if kind=='irregular' else n,ch)
            vals=x[:,:,:2].argmax(2)
            for i in range(len(ch)-1,-1,-1):
                a,b=ch[i]
                if a>=0:vals[:,i]=1-vals[:,a]*vals[:,b]
            assert np.array_equal(y,vals[:,0])
            rng.random(len(y)) # preserve capacity bank's action-uniform stream
            rows.append((ch,x,vals))
        out[f'{kind}-{size}']=rows
    # Complete internal-gate oracle, fresh arbitrary DAGs. Uniform assignments.
    rng=np.random.default_rng(822123);rows=[]
    for _ in range(4):
        ch=mb.dag(rng,100);lf=ch[:,0]<0;n=128;x=np.zeros((n,len(ch),3),'f')
        x[:,lf,:2]=np.eye(2,dtype='f')[rng.integers(2,size=(n,int(lf.sum())))];x[:,~lf,2]=1
        y=x[:,:,:2].argmax(2)
        for i in range(len(ch)-1,-1,-1):
            a,b=ch[i]
            if a>=0:y[:,i]=1-y[:,a]*y[:,b]
        rows.append((ch,x,y))
    out['dag100']=rows
    return out

def eval_bank(kind,w,banks,extended):
    out={}
    for name,rows in banks.items():
        has=hashlib.sha256();n=good=gc=gn=allg=pair=0;expected=0;labels=None;classgood=None
        for ch,x,y in rows:
            has.update(ch.tobytes());has.update(x.tobytes());has.update(y.tobytes())
            D=mb.depth(ch);T=6 if D<=3 else 2*(D+1)
            if extended:T=4*(D+1)
            gate=ch[:,0]>=0
            for start in range(0,len(x),32):
                z=y[start:start+32];p,_=cells.forward(kind,w,x[start:start+32],ch,T,allnodes=True)
                c=p.shape[-1];pred=p.argmax(-1);ok=pred==z
                n+=len(z);good+=int(ok[:,0].sum());gc+=int(ok[:,gate].sum());gn+=int(ok[:,gate].size);allg+=int(ok[:,gate].all(1).sum())
                expected+=float(p[np.arange(len(z)),0,z[:,0]].sum())
                if labels is None:labels=np.zeros(c,int);classgood=np.zeros(c,int)
                labels+=np.bincount(z[:,0],minlength=c);classgood+=np.bincount(z[ok[:,0],0],minlength=c)
                if name.startswith('flip'):pair+=int(ok[:,0].reshape(-1,2).all(1).sum())
        out[name]=dict(n=n,greedy=good,expected=expected/n,gate_correct=gc,gate_count=gn,all_gates=allg,classes=labels.tolist(),correct_by_class=classgood.tolist(),pair_both=pair if name.startswith('flip') else None,bank_sha256=has.hexdigest())
    return out

def train(d,kind,w,m,v,rngs,mode,start,end):
    rng,ar,pr=rngs;count=dict(wins=0,attempts=0,mixed=0,forward_node_ticks=0,backward_node_ticks=0);has=hashlib.sha256()
    for t in range(start+1,end+1):
        D=int(rng.integers(1,min(3,1+(t-1)//300)+1));ch=tr.tree(depth=D)
        if d=='nand':x,y=tr.tasks(d,rng,24,ch)
        else:
            br=np.random.default_rng(int(rng.integers(2**63)));k=np.zeros((24,len(ch)),int);g=ch[:,0]>=0;k[12:,g]=1
            if t>3000 and D>=2:k[6:18]=mb.fixed_tags(br,ch,12,'mixed')
            x,y=mb.balanced(ch,br,k);y=y[:,0]
        has.update(ch.tobytes());has.update(x.tobytes());has.update(y.tobytes())
        x=np.repeat(x,8,0);y=np.repeat(y,8);B=len(y);eps=pr.standard_normal((6,B,len(ch),cells.WIDTH[kind]),dtype='f')
        p,ca=cells.forward(kind,w,x,ch,6,.3*eps if mode in ('noise30','ce_noise') and t>1800 else None,True)
        a=(ar.random(B)[:,None]>np.cumsum(p,1)).sum(1).clip(0,p.shape[1]-1);r=(a==y).astype('f').reshape(-1,8);adv=(r-r.mean(1,keepdims=True)).reshape(-1);dl=p.copy()
        if mode.startswith('ce'):dl[np.arange(B),y]-=1;dl/=B
        else:dl[np.arange(B),a]-=1;dl*=adv[:,None]/B
        tr.step(w,m,v,cells.grad(kind,w,ca,dl),t,.003)
        count['wins']+=int(r.sum());count['attempts']+=B;count['mixed']+=int(((r.sum(1)>0)&(r.sum(1)<8)).sum());count['forward_node_ticks']+=6*B*len(ch);count['backward_node_ticks']+=6*B*len(ch)
    return count,has.hexdigest()

def main(a):
    t0=time.time();d=a.domain;kind=a.kind;seed=a.seed;mode=a.mode
    w=cells.init(kind,d,np.random.default_rng(seed));m={k:np.zeros_like(z) for k,z in w.items()};v={k:np.zeros_like(z) for k,z in w.items()};rngs=[np.random.default_rng(seed+i) for i in (10000,20000,30000)]
    banks=nand_banks() if d=='nand' else mb.banks()
    c0,h0=train(d,kind,w,m,v,rngs,mode,0,1800);fork=tr.digest(w,m,v)
    c1,h1=train(d,kind,w,m,v,rngs,mode,1800,3000)
    e0=eval_bank(kind,w,banks,False)
    if d==M:
        c2,h2=train(d,kind,w,m,v,rngs,mode,3000,4200);e=eval_bank(kind,w,banks,False)
    else:c2={k:0 for k in c0};h2=None;e=e0
    extended=eval_bank(kind,w,banks,True) if d=='nand' else None
    count={k:c0[k]+c1[k]+c2[k] for k in c0};H=cells.WIDTH[kind]
    # 2 FLOPs/multiplication-add pair; gate matrices dominate, omit nonlinearities.
    mats=w['self'].size+w['left'].size
    o=dict(config=vars(a),domain=d,kind=kind,width=H,seed=seed,mode=mode,params=sum(w0.size for w0 in w.values()),fork=fork,counts=count,task_hashes=[h0,h1,h2],
       approx_matmul_flops=(count['forward_node_ticks']+2*count['backward_node_ticks'])*2*mats,
       initial_mixed_endpoint=e0 if d==M else None,eval=e,extended=extended,weights={k:z.tolist() for k,z in w.items()},seconds=time.time()-t0)
    Path(a.out).write_text(json.dumps(o)+'\n')
    print(d,kind,seed,mode,round(o['seconds'],2),[(k,round(v['greedy']/v['n'],3)) for k,v in e.items() if k in ('full-3','irregular-256','dag100','mixed-d8-balanced','flip-d8')],flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--domain',choices=['nand',M],required=True);p.add_argument('--kind',choices=cells.WIDTH,required=True);p.add_argument('--seed',type=int,required=True);p.add_argument('--mode',choices=['fixed','noise30','ce','ce_noise'],required=True);p.add_argument('--out',required=True);main(p.parse_args())
