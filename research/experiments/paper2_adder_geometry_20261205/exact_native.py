"""Exact real finite native deadline witnesses via directed Arb ball arithmetic."""
from pathlib import Path
import json,sys,time,hashlib
from flint import arb,arb_mat,ctx
P=Path(__file__).resolve().parent
def ar(x):
    if isinstance(x,int): return arb(x)
    n,d=float(x).as_integer_ratio();return arb(n)/arb(d)
def weights(s):
    p=P.parent/'noise_addition_selected/results'/f'noise30-{s}.json'
    r=json.load(open(p))
    sh=hashlib.sha256(p.read_bytes()).hexdigest()
    q=json.load(open(P.parent/'paper2_automated_certification_20261203/adder_context'/f'K3-noise30-{s}.json'))
    assert sh==q['source_sha']
    return sh,r['weights']
def mat(rows): return arb_mat([[ar(z) for z in row] for row in rows])
def run(s,word,c,ticks):
    ctx.prec=max(1024,max(ticks)*8)
    sh,w=weights(s);S,N=mat(w['self']),mat(w['near']);O=mat(w['obs']);b=arlist=w['bias'];B=len(word)+1; H=len(b)
    obs=mat([[0,0,1,c]]+[[v//2,v%2,0,0] for v in word])*O+mat([b]*B)
    h=arb_mat(B,H);near=arb_mat(B,H)
    carries=[];sums=[]
    for a in word:
        cc=c+a//2+a%2;sums.append(cc%2);c=cc//2;carries.append(c)
    rec=[]
    for t in range(1,max(ticks)+1):
        for i in range(1,B):
            for j in range(H): near[i,j]=h[i-1,j]
        a=h*S+near*N+obs
        h=arb_mat([[a[i,j].tanh() for j in range(H)] for i in range(B)])
        if t in ticks:
            logs={}
            for name,truth in [('sum',sums),('carry',carries)]:
                read=h*mat([[v] for v in w[name]])
                ls=[(read[i+1,0]+ar(w[name+'_b'][0]))*(2*y-1) for i,y in enumerate(truth)]
                logs[name]=[str(v) for v in ls]
                if name=='sum': wrong=[i for i,v in enumerate(ls) if v.upper()<0];unknown=[i for i,v in enumerate(ls) if not v.lower()>0 and not v.upper()<0]
                else:fc=ls[-1]
            d={'tick':t,'sum_wrong_positions_zero_indexed':wrong,'sum_unknown':unknown,'final_carry_strict_wrong':bool(fc.upper()<0),'final_carry_strict_correct':bool(fc.lower()>0),'signed_margins':logs};rec.append(d)
            print(s,B-1,t,'wrong',wrong,'unknown',unknown,'final carry',str(fc)[:80],flush=True)
    return {'stream':s,'source_sha':sh,'word':word,'source_carry':int((obs[0,0]-obs[0,0])==arb(0)) if False else None,'precision':ctx.prec,'ticks':rec}
if __name__=='__main__':
    rows=json.load(open(P/'native.json'));out=[]
    for s,W,ti in [(1,32,0),(1,64,1),(2,128,0)]:
        r=next(x for x in rows if (x['stream'],x['W'])==(s,W));k=list(r['horizons'])[ti];q=min(r['witnesses'][k],key=lambda x:x['min'])
        ticks=[int(k),int(list(r['horizons'])[-1])]
        d=run(s,q['word'],q['carry'],ticks);d['source_carry']=q['carry'];out.append(d)
        (P/'exact-native.json').write_text(json.dumps(out,indent=2)+'\n')
