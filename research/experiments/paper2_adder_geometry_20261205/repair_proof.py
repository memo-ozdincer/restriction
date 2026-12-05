"""Exact successful semantic-edit counterpart: width247 causal prefix, only tag index232 changed."""
from pathlib import Path
import numpy as np,json,time,hashlib
from flint import arb,arb_mat,ctx
from exact_native import ar,mat,weights
P=Path(__file__).resolve().parent
q=json.load(open(P/'trapped.json'));word=q['word'][:247];changed=232;word[changed]=3-word[changed];c=q['carry'];W=len(word)
assert c==1 and all(a in (1,2) for a in word)
sh,w0=weights(2);w={k:np.asarray(v) for k,v in w0.items()};H=len(w['bias'])
obs=np.array([[0,0,1,c]]+[[v//2,v%2,0,0] for v in word]);ob=obs@w['obs']+w['bias'];center=np.zeros_like(ob)
for t in range(576):
    q=center@w['self']+ob;q[1:]+=center[:-1]@w['near'];center=np.tanh(q)
def lin(lo,hi,m):
    pos=np.maximum(m,0);neg=np.minimum(m,0)
    return lo@pos+hi@neg,hi@pos+lo@neg
lo=center-2e-5;hi=center+2e-5
for it in range(2000):
    l,h=lin(lo,hi,w['self']);a,b=lin(lo[:-1],hi[:-1],w['near']);l[1:]+=a;h[1:]+=b
    l=np.tanh(l+ob)-1e-5;h=np.tanh(h+ob)+1e-5
    if np.all(l>=lo)&np.all(h<=hi):break
    lo=np.minimum(lo,l-1e-8);hi=np.maximum(hi,h+1e-8)
    if (hi-lo).max()>.01:break
def constants(prec):
    ctx.prec=prec
    return mat(w0['self']),mat(w0['near']),mat(obs.tolist())*mat(w0['obs'])+mat([w0['bias']]*(W+1))
def step(x,S,N,O):
    y=arb_mat(W+1,H)
    for i in range(1,W+1):
        for j in range(H):y[i,j]=x[i-1,j]
    z=x*S+y*N+O
    return arb_mat([[(z[i,j].lower().tanh()).union(z[i,j].upper().tanh()) for j in range(H)] for i in range(W+1)])
def inside(x,e=arb(0)):
    sl=[];bad=0
    for i in range(W+1):
        for j in range(H):
            v=x[i,j]+e;l=ar(float(lo[i,j]));h=ar(float(hi[i,j]))
            a=v.lower()-l;b=h-v.upper();bad+=int(not (a>=0 and b>=0));sl.append(float(min(a.lower(),b.lower())))
    return bad,min(sl)
S,N,O=constants(384);z=arb_mat([[ar(float(l)).union(ar(float(h))) for l,h in zip(a,b)] for a,b in zip(lo,hi)])
bad,tail_slack=inside(step(z,S,N,O),arb(0,(arb(1)/100000).upper()))
margins={}
for k,sign in [('sum',-1),('carry',1)]:
    y=z*mat([[v] for v in w0[k]])
    v=[sign*(y[i,0]+ar(w0[k+'_b'][0])) for i in range(1,W+1)]
    margins[k]={'all_strict_correct':all(x.lower()>0 for x in v),'signed_lower_min':str(min(x.lower() for x in v)),'final_signed_bounds':[str(v[-1].lower()),str(v[-1].upper())]}
print('tail',bad,tail_slack,margins,flush=True)
out={'source_sha':sh,'word':word,'changed_position':changed,'carry':c,'tail_noncontainment':bad,'tail_slack':tail_slack,'margins':margins,'lo':lo.tolist(),'hi':hi.tolist(),'proposal_sweeps':it,'tail_epsilon':1e-5}
(P/'repair-proof.json').write_text(json.dumps(out,indent=2)+'\n')
if bad or not all(x['all_strict_correct'] for x in margins.values()):quit()
S,N,O=constants(512);h=arb_mat(W+1,H);t0=time.monotonic()
for t in range(1,577):
    h=step(h,S,N,O)
    if t%128==0:print('native',t,time.monotonic()-t0,flush=True)
bad,entry_slack=inside(h)
out.update({'native_entry_tick':576,'entry_noncontainment':bad,'entry_slack':entry_slack,'native_entry_proved':bad==0,'native_seconds':time.monotonic()-t0})
(P/'repair-proof.json').write_text(json.dumps(out,indent=2)+'\n');print('entry',bad,entry_slack,flush=True)
