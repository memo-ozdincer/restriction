"""Frozen float64 replay; candidate-only numerical diagnostic."""
import argparse,itertools,json,gzip
from pathlib import Path
import numpy as np
def step(h,x,w):
    b=(h+x)@w['block.qkv.weight'].T+w['block.qkv.bias'];q,k,v=np.split(b,3,axis=-1)
    score=((q*np.roll(k,1,axis=1)).sum(-1)-(q*k).sum(-1))/q.shape[-1]**.5
    alpha=1/(1+np.exp(-np.clip(score,-700,700)));alpha[:,0]=0
    att=v+alpha[...,None]*(np.roll(v,1,axis=1)-v)
    y=h+x+att@w['block.proj.weight'].T+w['block.proj.bias']
    def l(z,key):
        p=z-z.mean(-1,keepdims=True)
        return p/(np.mean(p*p,axis=-1,keepdims=True)+1e-5)**.5*w[key+'.weight']+w[key+'.bias']
    y=l(y,'block.norm1')
    z=np.maximum(0,y@w['block.ff1.weight'].T+w['block.ff1.bias'])@w['block.ff2.weight'].T+w['block.ff2.bias']
    return l(y+z,'block.norm2')
def model(path):
    md=json.loads(Path(path).read_text());w={k:np.array(v) for k,v in md['weights'].items()}
    return md,w
def initial(b,w):
    flags=np.zeros_like(b);flags[:,0]=1
    obs=np.stack([b,flags],-1)
    return obs@w['enc.weight'].T+w['enc.bias']
def bank(L):
    return np.array(list(itertools.product([0,1],repeat=L)),dtype=np.float64) if L<=8 else np.random.default_rng(50100+L).integers(0,2,(128,L)).astype('d')
def eval_word(md,w,L):
    b=bank(L);x=initial(b,w);h=x.copy();y=(np.cumsum(b,axis=1)%2).astype(bool);summary={};fe={};errmask=None
    for t in range(1,16*L+33):
        prev=h;h=step(h,x,w);z=(h@w['out.weight'].T+w['out.bias']).squeeze(-1);err=(z>0)!=y
        if t in (2*L+8,4*L+8,8*L+16,16*L+32):
            residual=(abs(h-prev)).max(-1)
            summary[str(t)]={'correct':int((~err.any(1)).sum()),'n':len(b),'bit':float((~err).mean()),'margin':float((z*(2*y.astype(int)-1)).min()),'wrong_site_residual_median':float(np.median(residual[err])) if err.any() else None,'wrong_site_residual_max':float(residual[err].max()) if err.any() else None,'max_residual':float(residual.max())}
            fe[str(t)]=np.where(err.any(1),err.argmax(1),-1).tolist()
            if t==4*L+8:errmask=err.copy()
            if t==16*L+32:summary[str(t)]['wrong_at_both']=int((errmask&err).sum())
    return summary,fe,b,y,h,z
def cluster(b,y,h,z,K):
    groups={}
    for i in range(len(b)):
        for j in range(K,b.shape[1]):
            key=''.join(map(str,b[i,j-K+1:j+1].astype(int)))+':'+str(int(y[i,j-K]))
            a=groups.setdefault(key,[])
            a.append((h[i,j],z[i,j]*(2*int(y[i,j])-1)))
    widths=[];margins=[];sizes=[]
    for a in groups.values():
        hs=np.asarray([x[0] for x in a]);widths.append(float(np.ptp(hs,0).max()));margins.append(min(x[1] for x in a));sizes.append(len(a))
    if not widths:return {}
    return {'groups':len(groups),'worst_diameter':max(widths),'median_diameter':float(np.median(widths)),'min_margin':float(min(margins)),'wrong_groups':int(sum(v<=0 for v in margins)),'median_examples':float(np.median(sizes))}
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('models',nargs='+');ap.add_argument('--widths',nargs='+',type=int,default=[5,8,16,32,64]);a=ap.parse_args()
    for path in a.models:
        md,w=model(path);result={};first_error={};clusters={}
        for L in a.widths:
            r,e,b,y,h,z=eval_word(md,w,L);result[L]=r;first_error[L]=e
            clusters[L]={K:cluster(b,y,h,z,K) for K in range(1,min(6,L-1)+1)}
            print(Path(path).name,L,r,clusters[L],flush=True)
        out=Path(path).stem+'.diagnostic.json'
        Path(out).write_text(json.dumps({'summary':result,'clusters':clusters,'first_error':first_error},indent=2))
