"""Local independent NumPy reconstruction of primary frozen endpoints.
No training code import or PyTorch dependency."""
import hashlib,json,math
from pathlib import Path
from collections import defaultdict
import numpy as np
from scipy.special import erf
P=Path(__file__).parent
M=['fixed','noise','horizon','horizon_noise']

def oracle(seq):
    st=[]
    for t in reversed(seq):
        if t<3:st.append(t)
        else:
            a,b=st.pop(),st.pop()
            if t==3:
                v=(0,1,2)[a] if (a-b)%3 in (0,1) else b
            elif t==4:v=(a+3-b)%3
            else:raise ValueError(t)
            st.append(v)
    assert len(st)==1
    return st[0]

def sequence(rng,n):
    if n==1:return [int(rng.integers(3))]
    l=int(rng.integers(1,n));op=int(rng.integers(2))+3
    return [op]+sequence(rng,l)+sequence(rng,n-l)

def bank(rng,n,B):
    t=[sequence(rng,n) for _ in range(B)]
    return np.asarray([[5]+s for s in t]),np.asarray([oracle(s) for s in t])
def pairbank(rng,n,B):
    a,b,v,w=[],[],[],[]
    for _ in range(B):
        while True:
            t=sequence(rng,n);u=t.copy();i,j=rng.choice([k for k,x in enumerate(t) if x<3],size=2,replace=False)
            u[i],u[j]=u[j],u[i]
            p,q=oracle(t),oracle(u)
            if p!=q:break
        assert sorted(t)==sorted(u)
        a.append([5]+t);b.append([5]+u);v.append(p);w.append(q)
    return np.array(a),np.array(v),np.array(b),np.array(w)

def predict(w,x,T):
    w={k:np.asarray(a,dtype='f') for k,a in w.items()}
    B,N=x.shape;E=w['enc.weight'][x];h=E
    H=E.shape[-1];heads=w['rel'].shape[0]
    dist=np.arange(N)[None,:]-np.arange(N)[:,None]
    bias=w['rel'][:,dist.clip(-8,8)+8][None]
    def linear(x,name):return x@w[name+'.weight'].T+w[name+'.bias']
    def norm(x,name):
        z=x-x.mean(-1,keepdims=True)
        return z/np.sqrt((z*z).mean(-1,keepdims=True)+1e-5)*w[name+'.weight']+w[name+'.bias']
    for _ in range(T):
        q,k,v=linear(norm(h+E,'n1'),'qkv').reshape(B,N,3,heads,H//heads).transpose(2,0,3,1,4)
        scores=(q@k.transpose(0,1,3,2))/np.sqrt(np.float32(H//heads))+bias
        scores=np.exp(scores-scores.max(-1,keepdims=True));scores/=scores.sum(-1,keepdims=True)
        att=(scores@v).transpose(0,2,1,3).reshape(B,N,H)
        h=h+linear(att,'proj')
        f=linear(norm(h,'n2'),'ff.0');g=.5*f*(1+erf(f/np.sqrt(np.float32(2))))
        h=norm(h+linear(g,'ff.2')+E,'ns')
    z=linear(h[:,0],'out');z=np.exp(z-z.max(-1,keepdims=True));return z/z.sum(-1,keepdims=True)

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def check_metrics(p,y,r):
    n=len(y);correct=int((p.argmax(1)==y).sum());expected=float(p[np.arange(n),y].mean())
    assert n==r['n'] and correct==r['greedy'],(n,correct,r)
    assert abs(expected-r['expected'])<2e-4,(expected,r)
    return abs(expected-r['expected'])

def replay(d):
    w=d['weights'];errors=[]
    for n,T in ((4,4),(8,16),(16,32)):
        x,y=bank(np.random.default_rng(8700+n),n,64)
        a,b,c,e=pairbank(np.random.default_rng(9700+n),n,64)
        p,pa,pc=[np.concatenate([predict(w,xx,T) for xx in np.array_split(t,4)]) for t in (x,a,c)]
        r=d['eval'][f'{n}-{T}'];errors.extend([check_metrics(p,y,r),check_metrics(pa,b,r['pair_a']),check_metrics(pc,e,r['pair_b'])])
        assert int(((pa.argmax(1)==b)&(pc.argmax(1)==e)).sum())==r['pair_both']
    x=np.array([[5,t,i,j] for t in (3,4) for i in range(3) for j in range(3)])
    y=np.array([oracle(s[1:]) for s in x]);errors.append(check_metrics(predict(w,x,4),y,d['eval']['primitive']))
    return max(errors)

def training_banks(cfg):
    r=np.random.default_rng(cfg['seed']+10000);h=hashlib.sha256();o={}
    for phase in ('prefix','suffix'):
        token,pair=0,0
        for i in range(cfg[phase]):
            n=int(r.integers(2,5));x,y=bank(r,n,16);x=np.repeat(x,4,0);y=np.repeat(y,4)
            h.update(x.tobytes()+y.tobytes());token+=len(x)*x.shape[1]*4;pair+=len(x)*x.shape[1]**2*4
        o[phase]=(h.hexdigest(),token,pair)
    return o

def main():
    records={}
    for row in (P/'results.sha256').read_text().splitlines():
        expect,name=row.split();p=P/name;assert sha(p)==expect,(name,expect,sha(p))
        d=json.loads(p.read_text());c=d['config'];key=(c['prefix_objective'],c['seed'],c['mode']);assert key not in records;records[key]=d
    assert set(records)=={(obj,s,m) for obj in ('rl','ce') for s in (42,43) for m in M}
    errors={};rows=[]
    for obj in ('rl','ce'):
        for seed in (42,43):
            a=records[(obj,seed,'fixed')];banks=training_banks(a['config'])
            for mode in M:
                d=records[(obj,seed,mode)];assert d['fork']==a['fork'],(obj,seed,mode)
                assert d['counts']['prefix']==a['counts']['prefix'],(obj,seed,mode)
                for phase,(h,tt,pt) in banks.items():
                    c=d['counts'][phase];assert (c['bank_sha256'],c['token_ticks'],c['pair_ticks'])==(h,tt,pt)
                    assert c['attempts']==64*d['config'][phase] and c['updates']==d['config'][phase]
                errors[f'{obj}-{seed}-{mode}']=replay(d)
                f=d['fork']['eval'];qual=f['primitive']['greedy']==18 and f['4-4']['greedy']>=58
                rows.append(dict(prefix=obj,seed=seed,mode=mode,qualifies=qual,fork=f,counts=d['counts'],eval=d['eval'],parameters=d['params'],seconds=d['seconds']))
                print(obj,seed,mode,'qualified',qual,'native',d['eval']['4-4']['greedy'],'OOD16',d['eval']['16-32']['greedy'],'paired',d['eval']['16-32']['pair_both'],flush=True)
    (P/'audit.json').write_text(json.dumps(dict(records=len(records),max_probability_error=max(errors.values()),replay_probability_errors=errors,rows=rows),indent=2)+'\n')
if __name__=='__main__':main()
