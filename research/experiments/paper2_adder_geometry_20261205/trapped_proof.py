"""Exact native-to-wrong invariant proof attempt for a prespecified failed W256 stream2 word."""
from pathlib import Path
import json,sys,time,hashlib
import numpy as np
from flint import arb,arb_mat,ctx
from exact_native import ar,mat,weights
P=Path(__file__).resolve().parent
q=json.load(open(P/'trapped.json'));word=q['word'];c=q['carry'];W=len(word)
sh,w0=weights(2);w={k:np.asarray(a) for k,a in w0.items()};H=len(w['bias'])
ob=np.array([[0,0,1,c]]+[[v//2,v%2,0,0] for v in word])@w['obs']+w['bias']
center=np.load(P/'trapped.npz')['t576']
def lin(lo,hi,m):
    pos=np.maximum(m,0);neg=np.minimum(m,0)
    return lo@pos+hi@neg,hi@pos+lo@neg
def step(lo,hi,e):
    l,h=lin(lo,hi,w['self']);a,b=lin(lo[:-1],hi[:-1],w['near']);l[1:]+=a;h[1:]+=b
    return np.tanh(l+ob)-e,np.tanh(h+ob)+e
def propose(e):
    r=max(1e-7,e*2);lo=center-r;hi=center+r
    for t in range(2000):
        l,h=step(lo,hi,e)
        if np.all(l>=lo)&np.all(h<=hi):
            return t,lo,hi
        lo=np.minimum(lo,l-1e-8);hi=np.maximum(hi,h+1e-8)
        if (hi-lo).max()>.01:break
    return t,lo,hi
def interval(lo,hi):
    l,h=ar(float(lo)),ar(float(hi));return (l+h)/2+arb(0,(h-l)/2)
def one_step(h):
    n=arb_mat(W+1,H)
    for i in range(1,W+1):
        for j in range(H):n[i,j]=h[i-1,j]
    z=h*S+n*N+O
    return arb_mat([[(z[i,j].lower().tanh()).union(z[i,j].upper().tanh()) for j in range(H)] for i in range(W+1)])
if __name__=='__main__':
    ctx.prec=256
    S,N=mat(w0['self']),mat(w0['near']);O=mat([[0,0,1,c]]+[[v//2,v%2,0,0] for v in word])*mat(w0['obs'])+mat([w0['bias']]*(W+1))
    result={'source_sha':sh,'word':word,'carry':c,'stream':2,'attempts':[]}
    for eps in (1e-5,1e-8,0.0):
        it,lo,hi=propose(eps)
        print('proposal',eps,it,float((hi-lo).max()),flush=True)
        z=arb_mat([[interval(a,b) for a,b in zip(l,h)] for l,h in zip(lo,hi)])
        im=one_step(z)
        err=arb(0,arb(str(eps)));bad=[]
        for i in range(W+1):
            for j in range(H):
                y=im[i,j]+err
                if not y.lower()>=ar(float(lo[i,j])) or not y.upper()<=ar(float(hi[i,j])):bad.append((i,j))
        # exact dyadic input endpoints; actual mathematical word all propagate, carry1 hence sum0.
        m=z*mat([[v] for v in w0['sum']]);fc=z*mat([[v] for v in w0['carry']]);wrong=[i for i in range(W) if (m[i+1,0]+ar(w0['sum_b'][0])).lower()>0]
        finalwrong=(fc[W,0]+ar(w0['carry_b'][0])).upper()<0
        row={'epsilon':eps,'proposal_sweeps':it,'width':float((hi-lo).max()),'noncontainment':len(bad),'first_bad':bad[:10],'wrong_sum':wrong,'final_carry_wrong':bool(finalwrong)}
        print(row,flush=True);result['attempts'].append(row)
        if not bad and wrong and finalwrong:
            result.update({'lo':lo.tolist(),'hi':hi.tolist(),'tail_epsilon':eps,'tail_proved':True});break
    (P/'trapped-proof.json').write_text(json.dumps(result,indent=2)+'\n')
    if not result.get('tail_proved'):quit()
    # independently verify finite native entry: adapt precision on prior failed enclosure only, no trajectory acceptance based on sampled floats.
    for prec in [512,1024,2048,4096,8192]:
        ctx.prec=prec
        S,N=mat(w0['self']),mat(w0['near']);O=mat([[0,0,1,c]]+[[v//2,v%2,0,0] for v in word])*mat(w0['obs'])+mat([w0['bias']]*(W+1))
        h=arb_mat(W+1,H);t0=time.time();r=[];passed=False
        for t in range(1,577):
            h=one_step(h)
            if t%64==0:
                maximal=max(float(h[i,j].rad().upper()) for i in range(W+1) for j in range(H));r.append({'t':t,'maxrad':maximal});print('entry',prec,t,maximal,'seconds',time.time()-t0,flush=True)
                if maximal>.001:break
        if t==576:
            bad=[(i,j) for i in range(W+1) for j in range(H) if not h[i,j].lower()>=ar(float(lo[i,j])) or not h[i,j].upper()<=ar(float(hi[i,j]))]
            passed=not bad
        else:bad=[]
        result['entry_attempts']=result.get('entry_attempts',[])+[{'precision':prec,'last_tick':t,'trace':r,'passed':passed,'bad_count':len(bad)}]
        print('entry pass',passed,'bad',len(bad),flush=True)
        if passed:result['native_entry_proved']=True;result['native_entry_tick']=576
        (P/'trapped-proof.json').write_text(json.dumps(result,indent=2)+'\n')
        if passed:break
