"""Frozen diagnostic of whole-word arithmetic computation."""
from pathlib import Path
import hashlib,json
import numpy as np
import base
ROOT=Path(__file__).resolve().parent
WIDTH=64; N=64; T=256; SEED=931177

def label(x):
    y=[];incoming=[];lags=[];types=[]
    for row in x:
        c=int(row[0,3]);cnt=0;s=[];cs=[];ls=[];ts=[]
        aa=row[1:,0].astype(int);bb=row[1:,1].astype(int)
        for a,b in zip(aa,bb):
            cs.append(c);ls.append(cnt);ts.append(a+b);z=a+b+c;s.append(z%2);c=z//2;cnt=cnt+1 if a!=b else 0
        s.append(c);word=sum(int(b)<<i for i,b in enumerate(s));ref=sum(int(b)<<i for i,b in enumerate(aa))+sum(int(b)<<i for i,b in enumerate(bb))+int(row[0,3])
        assert word==ref==base.scalar_value(row)
        y.append(s);incoming.append(cs);lags.append(ls);types.append(ts)
    return np.array(y),np.array(incoming),np.array(lags),np.array(types)
def make_bank(kind):
    rng=np.random.default_rng(SEED+('boundary','generated','overridden','uniform').index(kind))
    x=np.zeros((N,WIDTH+1,4),'f');x[:,0,2]=1;x[:,0,3]=rng.integers(2,size=N)
    x[:,1:,0]=rng.integers(2,size=(N,WIDTH));x[:,1:,1]=rng.integers(2,size=(N,WIDTH))
    if kind=='uniform':return x
    x[:,1:,1]=1-x[:,1:,0]
    z=x.copy()
    if kind=='boundary':x[:,0,3]=0;z[:,0,3]=1
    else:
        x[:,9,0:2]=0;z[:,9,0:2]=1
        if kind=='overridden':
            shared=rng.integers(2,size=N)
            x[:,33,0]=x[:,33,1]=shared;z[:,33,0]=z[:,33,1]=shared
    return np.concatenate((x,z))
def summarize(w,kind):
    x=make_bank(kind);y,inc,lag,typ=label(x);h=np.zeros((len(x),WIDTH+1,len(w['sum'])),'f');bx=x@w['obs']+w['bias'];near=np.zeros_like(h)
    first=np.full((WIDTH+1,),T+1);last_incorrect=np.zeros((WIDTH+1,),int);record={}
    selected=(6,16,32,64,128,256)
    for t in range(1,T+1):
        near[:,1:]=h[:,:-1];h=np.tanh(h@w['self']+near@w['near']+bx)
        logits=np.concatenate([h[:,1:]@w['sum']+w['sum_b'][0],(h[:,-1]@w['carry']+w['carry_b'][0])[:,None]],1)
        p=base.sigmoid(logits);q=np.where(y,p,1-p).astype('d');correct=(p>.5)==y
        if kind!='uniform':
            correct_pair=correct[:N]&correct[N:];good=(correct_pair.mean(0)>=.95)
        else:good=correct.mean(0)>=.95
        first=np.where(good&(first==T+1),t,first);last_incorrect=np.where(~good,t,last_incorrect)
        if t in selected:
            d={'expected_word':float(q.prod(1).mean()),'greedy_words':int(correct.all(1).sum()),'n':len(x),'per_bit_exact':q.mean(0).tolist(),'per_bit_greedy':correct.mean(0).tolist()}
            if kind!='uniform':
                d['both_pair_correct']=correct_pair.mean(0).tolist();d['both_words']=int((correct[:N].all(1)&correct[N:].all(1)).sum())
                d['sign_difference_fidelity']=(((p[:N]>.5)!=(p[N:]>.5))==(y[:N]!=y[N:])).mean(0).tolist()
            else:
                d['local_error_by_type_lag']={}
                for a in (0,1,2):
                    for lo,hi in ((0,0),(1,2),(3,5),(6,64)):
                        mask=(typ==a)&(lag>=lo)&(lag<=hi);d['local_error_by_type_lag'][f'{a}:{lo}-{hi}']=[int(mask.sum()),float((1-q[:,:-1])[mask].mean()) if mask.any() else None]
            record[str(t)]=d
    return {'first_95_correct':first.tolist(),'durable_95_correct_from':(last_incorrect+1).tolist(),'record':record,'bank_sha256':hashlib.sha256(x.tobytes()+y.tobytes()).hexdigest()}
def main():
    src=ROOT.parent/'noise_addition_selected/results'
    out=[]
    for f in sorted(src.glob('*.json')):
        if f.name=='summary.json':continue
        r=json.loads(f.read_text());w={k:np.array(v,'f') for k,v in r['weights'].items()}
        row={'policy':f.stem,'source_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'banks':{k:summarize(w,k) for k in ('boundary','generated','overridden','uniform')}}
        out.append(row)
        print(f.stem,{k:round(v['record']['256']['expected_word'],4) for k,v in row['banks'].items()},flush=True)
    assert len(out)==12
    for k in ('boundary','generated','overridden','uniform'):assert len({r['banks'][k]['bank_sha256'] for r in out})==1
    (ROOT/'results.json').write_text(json.dumps(out))
if __name__=='__main__':main()
