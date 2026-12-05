"""Recompute the certificate from serialized endpoints; no proposal search or NumPy."""
from pathlib import Path
import json,hashlib,time
from flint import arb,arb_mat,ctx
P=Path(__file__).resolve().parent
cert=json.load(open(P/'trapped-proof.json'));W=len(cert['word']);s=cert['stream'];c=cert['carry'];H=16
p=P.parent/'noise_addition_selected/results'/f'noise30-{s}.json';assert hashlib.sha256(p.read_bytes()).hexdigest()==cert['source_sha'];w=json.load(open(p))['weights']
assert cert['tail_proved'] and cert['native_entry_proved'];assert c==1 and all(a in (1,2) for a in cert['word'])
def a(x):
    if isinstance(x,int):return arb(x)
    n,d=float(x).as_integer_ratio();return arb(n)/arb(d)
def mat(rows):return arb_mat([[a(z) for z in row] for row in rows])
def constants(prec):
    ctx.prec=prec
    return mat(w['self']),mat(w['near']),mat([[0,0,1,c]]+[[z//2,z%2,0,0] for z in cert['word']])*mat(w['obs'])+mat([w['bias']]*(W+1))
def step(x,S,N,O):
    y=arb_mat(W+1,H)
    for i in range(1,W+1):
        for j in range(H):y[i,j]=x[i-1,j]
    z=x*S+y*N+O
    return arb_mat([[(z[i,j].lower().tanh()).union(z[i,j].upper().tanh()) for j in range(H)] for i in range(W+1)])
def check_inside(x,e=arb(0)):
    ls=[]
    for i in range(W+1):
        for j in range(H):
            v=x[i,j]+e;l,h=a(cert['lo'][i][j]),a(cert['hi'][i][j]);lo=v.lower()-l;hi=h-v.upper()
            assert lo>=0 and hi>=0, (i,j,str(lo),str(hi))
            ls.append(float(min(lo.lower(),hi.lower())))
    return min(ls)
if __name__=='__main__':
    S,N,O=constants(384)
    L,Hh=cert['lo'],cert['hi'];z=arb_mat([[a(l).union(a(h)) for l,h in zip(ls,hs)] for ls,hs in zip(L,Hh)])
    err=arb(0,(arb(1)/100000).upper());slack=check_inside(step(z,S,N,O),err)
    margins={}
    for k,sign in [('sum',-1),('carry',1)]:
        y=z*mat([[v] for v in w[k]])
        v=[sign*(y[i,0]+a(w[k+'_b'][0])) for i in range(1,W+1)]
        correct=[i for i,x in enumerate(v) if x.lower()>0];wrong=[i for i,x in enumerate(v) if x.upper()<0]
        assert len(correct)+len(wrong)==W and wrong==list(range(246,256))
        margins[k]={'correct':correct,'wrong':wrong,'all_signed':[[float(x.lower()),float(x.upper())] for x in v], 'wrong_upper_max':str(max(x.upper() for i,x in enumerate(v) if i in wrong)), 'correct_lower_min':str(min(x.lower() for i,x in enumerate(v) if i in correct))}
    print('tail verified; minimum slack',slack,'first wrong',margins['sum']['wrong'][0],flush=True)
    S,N,O=constants(768);h=arb_mat(W+1,H);t0=time.monotonic()
    for t in range(1,cert['native_entry_tick']+1):
        h=step(h,S,N,O)
    entryslack=check_inside(h)
    out={'verified':True,'source_sha':cert['source_sha'],'tail_min_expansion_slack':slack,'entry_min_slack':entryslack,'entry_tick':cert['native_entry_tick'],'tail_precision':384,'entry_precision':768,'margins':margins,'native_seconds':time.monotonic()-t0}
    print('native entry verified',entryslack,'seconds',out['native_seconds'],flush=True);(P/'replay-trapped.json').write_text(json.dumps(out,indent=2)+'\n')
