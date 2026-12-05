"""Native frozen mixed adder exploration; no random hidden starts."""
from pathlib import Path
import sys,json,time,itertools
import numpy as np
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'paper2_relational_trace_20261203'))
from trace import load
rng=np.random.default_rng(591825)
def samples(W):
    # grouped cases, same tasks both streams
    bank=[]
    for kind in range(4):
        for _ in range(32):
            if kind==0: z=rng.integers(4,size=W)
            elif kind==1: z=rng.integers(1,3,size=W)
            elif kind==2: # mixed stretches with rare resets
                z=rng.integers(1,3,size=W)
                mask=rng.random(W)<.035
                z[mask]=3*rng.integers(2,size=mask.sum())
            else: # random switching runs
                z=np.ones(W,int)
                t=0
                while t<W:
                    k=int(rng.integers(1,13));z[t:t+k]=rng.integers(1,3);t+=k
                z[rng.integers(W)]=0;z[rng.integers(W)]=3
            bank.append((kind,z))
    for z in [np.ones(W,int),np.full(W,2),1+np.arange(W)%2,2-np.arange(W)%2]:
        bank.append((4,z))
        for k in (1,W//2,W-1):
            q=z.copy();q[k:]=3-q[k:];bank.append((5,q))
            q=z.copy();q[k]=0;bank.append((6,q))
            q=z.copy();q[k]=3;bank.append((6,q))
    return [(kind,z.tolist(),c) for kind,z in bank for c in (0,1)]
def setup(w,words,carry):
    B,W=words.shape
    ob=np.zeros((B,W+1,4));ob[:,1:,0]=words//2;ob[:,1:,1]=words%2;ob[:,0,2]=1;ob[:,0,3]=carry
    c=carry.copy();s=[];cs=[]
    for j in range(W):
        v=c+words[:,j]//2+words[:,j]%2;s.append(v%2);c=v//2;cs.append(c)
    return ob@w['obs']+w['bias'],np.array(s).T,np.array(cs).T
def evaluate(w,words,carry,horizons):
    words=np.asarray(words);carry=np.asarray(carry)
    ob,s,cs=setup(w,words,carry);h=np.zeros_like(ob);out={}
    for t in range(1,max(horizons)+1):
        xp=h@w['self']+ob
        xp[:,1:]+=h[:,:-1]@w['near']
        h=np.tanh(xp)
        if t in horizons:
            sg=(h[:,1:]@w['sum']+w['sum_b'][0])*(2*s-1)
            cg=(h[:,1:]@w['carry']+w['carry_b'][0])*(2*cs-1)
            # all sum bits plus final native carry; intermediate carry diagnostic only
            m=np.minimum(sg.min(1),cg[:,-1])
            out[t]=(m,sg,cg)
    return out
def run():
    all=[]
    for W in (32,64,128,256):
        data=samples(W);k,word,carry=zip(*data);word=np.array(word);carry=np.array(carry)
        horizons=[max(49,W+24),2*W+64,4*W+64]
        for stream in (1,2):
            p,w=load(stream);t0=time.time();ev=evaluate(w,word,carry,horizons)
            rec={'stream':stream,'W':W,'n':len(data),'horizons':{},'witnesses':{}}
            for T,(m,s,cg) in ev.items():
                i=np.argmin(m);rec['horizons'][T]={'minimum_margin':float(m[i]),'wrong_or_tie':int((m<=0).sum()),'minimum_all_carry_margin':float(cg.min()),'by_kind':{str(g):{'n':int((np.asarray(k)==g).sum()),'min':float(m[np.asarray(k)==g].min()),'wrong_or_tie':int((m[np.asarray(k)==g]<=0).sum())} for g in sorted(set(k))}}
                ix=np.where(m<=0)[0];ix=np.unique(np.r_[ix,i])
                rec['witnesses'][T]=[{'i':int(j),'kind':int(k[j]),'word':word[j].tolist(),'carry':int(carry[j]),'min':float(m[j]),'worst_bit':int(s[j].argmin()),'final_carry_margin':float(cg[j,-1]),'sum_margin':float(s[j].min())} for j in ix]
            rec['seconds']=time.time()-t0;all.append(rec)
            (P/'native.json').write_text(json.dumps(all,indent=2)+'\n'); print(stream,W,rec['horizons'],rec['seconds'],flush=True)
if __name__=='__main__':run()
