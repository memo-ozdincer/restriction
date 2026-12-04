"""Validated Arb-ball enclosure of real shared transformer maps. No floating
point proposal enters the proof except as an exactly represented dyadic center.
Certificate acceptance uses only Arb strict interval comparisons."""
from pathlib import Path
import numpy as np,itertools,math,json,hashlib,sys
from flint import arb,arb_mat,ctx
P=Path(__file__).parent
raw=(P/'model-8.json').read_bytes()
model=json.loads(raw); H=model['H']; weights={k:np.asarray(v,dtype=np.float64) for k,v in model['weights'].items()}
assert H==8 and model['eval']['2:12']['correct']==4 and model['eval']['2:48']['correct']==4
def exact(v):
    # Every JSON float is a binary32 weight serialized without loss; exact float64 rational.
    n,d=float(v).as_integer_ratio()
    return arb(n)/arb(d)
def ar(v):
    return v if isinstance(v,arb) else exact(v)
def const():
    return {k:np.vectorize(exact,otypes=[object])(v).tolist() for k,v in weights.items()}
RELUKINKS=0
def relu(x):
    global RELUKINKS
    if isinstance(x,Jet):
        if x.a>0:return x
        if x.a<0:return Jet(arb(0),x.d*0)
        RELUKINKS+=1
        # Clarke derivative set: all slopes in [0,1]; hull encloses the kink.
        return Jet(x.a.max(arb(0)),x.d*arb('0.5','0.5'))
    return x.max(arb(0))
class Jet:
    """A scalar value ball plus row vector of all partial derivative balls."""
    def __init__(self,a,d):
        self.a=a;self.d=d
    def __add__(s,x):
        return Jet(s.a+x.a,s.d+x.d) if isinstance(x,Jet) else Jet(s.a+ar(x),s.d)
    __radd__=__add__
    def __neg__(s):return Jet(-s.a,-s.d)
    def __sub__(s,x):return s+-x
    def __rsub__(s,x):return -s+x
    def __mul__(s,x):
        return Jet(s.a*x.a,s.d*x.a+x.d*s.a) if isinstance(x,Jet) else Jet(s.a*ar(x),s.d*ar(x))
    __rmul__=__mul__
    def __truediv__(s,x):
        if isinstance(x,Jet):return s*x.inv()
        return Jet(s.a/ar(x),s.d/ar(x))
    def __rtruediv__(s,x):return s.inv()*x
    def inv(s):
        if not (s.a>0 or s.a<0):raise ArithmeticError("division interval contains zero")
        t=1/s.a; return Jet(t,-s.d*t*t)
    def exp(s):
        z=s.a.exp();return Jet(z,s.d*z)
    def sqrt(s):
        if not s.a>0:raise ArithmeticError("sqrt interval not positive")
        z=s.a.sqrt();return Jet(z,s.d/(2*z))
# Exact model constants: binary floating weights, binary64 literal epsilon and sqrt(H) divisor
# used in the Python forward. Torch implementation rounds intermediate operations;
# this certifies the corresponding exact-real function, not that implementation.
def linear(x,w,b):
    return [sum((v*a for v,a in zip(x,row)),bias) for row,bias in zip(w,b)]
def enc(word,w):
    return [linear([arb(b),arb(i==0)],w['enc.weight'],w['enc.bias']) for i,b in enumerate(word)]
def ln(x,w,b):
    m=sum(x)/len(x);p=[v-m for v in x]
    var=sum((v*v for v in p))/len(x)
    # Real LayerNorm is analytic because epsilon >0; interval variance may lose this.
    s=(var+exact(1e-5)).sqrt()
    return [v/s*a+c for v,a,c in zip(p,w,b)]
def step(h,x,w):
    b=[linear([v+z for v,z in zip(a,c)],w['block.qkv.weight'],w['block.qkv.bias']) for a,c in zip(h,x)]
    def get(i):return b[i][:H],b[i][H:2*H],b[i][2*H:]
    out=[]
    for i in range(len(h)):
        q,k,v=get(i)
        if i:
            _,pk,pv=get(i-1)
            s=sum(a*c-a*d for a,c,d in zip(q,pk,k))/exact(H**.5)
            alpha=1/(1+(-s).exp())
            att=[a+alpha*(c-a) for a,c in zip(v,pv)]
        else:att=v
        y=linear(att,w['block.proj.weight'],w['block.proj.bias'])
        y=ln([a+b+c for a,b,c in zip(h[i],x[i],y)],w['block.norm1.weight'],w['block.norm1.bias'])
        z=linear([relu(a) for a in linear(y,w['block.ff1.weight'],w['block.ff1.bias'])],w['block.ff2.weight'],w['block.ff2.bias'])
        out.append(ln([a+b for a,b in zip(y,z)],w['block.norm2.weight'],w['block.norm2.bias']))
    return out
def read(h,w):return [linear(a,w['out.weight'],w['out.bias'])[0] for a in h]
def flat(x):return [a for row in x for a in row]
def nstep(h,x,w):
    # Only proposal generation uses ordinary double arithmetic.
    b=(h+x)@w['block.qkv.weight'].T+w['block.qkv.bias'];q,k,v=np.split(b,3,axis=-1)
    score=((q*np.roll(k,1,axis=0)).sum(-1)-(q*k).sum(-1))/H**.5
    alpha=1/(1+np.exp(-np.clip(score,-700,700)));alpha[0]=0
    att=v+alpha[:,None]*(np.roll(v,1,axis=0)-v)
    y=h+x+att@w['block.proj.weight'].T+w['block.proj.bias']
    def l(z,key):
        p=z-z.mean(-1,keepdims=True)
        return p/(np.mean(p*p,axis=-1,keepdims=True)+1e-5)**.5*w[key+'.weight']+w[key+'.bias']
    y=l(y,'block.norm1')
    z=np.maximum(0,y@w['block.ff1.weight'].T+w['block.ff1.bias'])@w['block.ff2.weight'].T+w['block.ff2.bias']
    return l(y+z,'block.norm2')
def nenc(word):
    obs=np.stack([np.asarray(word),np.arange(len(word))==0],-1)
    return obs@weights['enc.weight'].T+weights['enc.bias']
def getcenter(word):
    x=nenc(word);h=x.copy();trajectory=[]
    for i in range(512):
        hnew=nstep(h,x,weights);trajectory.append(hnew);h=hnew
    return h, max(np.abs(trajectory[-1]-trajectory[-2]).flat)
def maxball(xs):
    it=iter(xs); m=next(it)
    for x in it:m=m.max(x)
    return m
def minball(xs):
    it=iter(xs); m=next(it)
    for x in it:m=m.min(x)
    return m
def norm(J):
    return maxball(sum(J[i,j].abs_upper() for j in range(J.ncols())) for i in range(J.nrows()))
def min_margin(h,word,w):
    desired=np.cumsum(word)%2
    m=[v if y else -v for v,y in zip(read(h,w),desired)]
    if all(x>0 for x in m):
        return minball(m)
    raise ArithmeticError("head margin not strictly positive")
def balls(c,r):
    return [[a+arb(0,r) for a in row] for row in c]
def jac(h,x,w):
    global RELUKINKS
    RELUKINKS=0
    D=len(h)*H
    jet=[[Jet(a,arb_mat(1,D,[int(i==j*H+k) for i in range(D)])) for k,a in enumerate(row)] for j,row in enumerate(h)]
    out=flat(step(jet,x,w))
    return arb_mat(D,D,[a.d[0,i] for a in out for i in range(D)])
def trial(word,max_power=16):
    ctx.prec=160; w=const(); x=enc(word,w); center,drift=getcenter(word); c=[[exact(v) for v in row] for row in center]
    moved=step(c,x,w); delta=maxball(abs(a-b).abs_upper() for a,b in zip(flat(c),flat(moved)))
    J0=jac(c,x,w); # certified lower bound via largest absolute row sum
    low=maxball(sum(J0[i,j].abs_lower() for j in range(J0.ncols())) for i in range(J0.nrows()))
    print('word',word,'drift',drift,'delta',delta,'one_step_lower',low,flush=True)
    attempts=[]
    Rlist=('1e-3','1e-4','1e-5','1e-6','1e-7')
    for Rstr in Rlist:
        R=arb(Rstr)
        try:
            outer=balls(c,R); m=min_margin(outer,word,w); J=jac(outer,x,w)
        except (ArithmeticError,ValueError) as e:
            attempts.append(dict(R=Rstr,error=str(e)));continue
        M=J; norms=[arb(1)]
        for k in range(1,max_power+1):
            norms.append(norm(M));M=J*M
        attempts.append(dict(R=Rstr,norms=[str(v) for v in norms],margin=str(m)))
        # Mean-value expansion x_{i+1}-c=e+J_i(x_i-c); product enclosure J^i.
        # Return if all intermediate norm bounds < R and k-step <= r.
        for k in (1,2,4,8,16):
            if not norms[k]<1:continue
            for fac in ('0.25','0.1','0.01','0.001','0.0001'):
                r=R*arb(fac)
                errors=[norms[t]*r+delta*sum(norms[:t]) for t in range(1,k+1)]
                if all(e<R for e in errors) and errors[-1]<r:
                    # native entry exact interval by much higher precision, finite root
                    ret={'word':list(word),'center':center.tolist(),'k':k,'r':str(r),'R':Rstr,'r_factor':fac,'norms':[str(x) for x in norms[:k+1]],'delta':str(delta),'one_step_lower':str(low),'margin':str(m),'errors':[str(e) for e in errors],'attempts':attempts}
                    print('PASS conditional',ret['word'],k,Rstr,fac,'end',errors[-1],flush=True)
                    return ret
    return {'word':list(word),'center':center.tolist(),'one_step_lower':str(low),'delta':str(delta),'attempts':attempts,'failure':'no valid return'}
def entry(word,proof):
    # High-precision ball replay from exactly encoded native initialization. 
    ctx.prec=4096
    w=const();x=enc(word,w);h=x
    c=[[exact(v) for v in row] for row in proof['center']]
    r=arb(proof['R'])*arb(proof['r_factor'])
    for t in range(1,513):
        h=step(h,x,w)
        if t in (12,24,48,64,96,128,192,256,384,512):
            margin=None
            try: margin=str(min_margin(h,word,w))
            except ArithmeticError:pass
            distance=maxball(abs(a-b).abs_upper() for a,b in zip(flat(c),flat(h)))
            print('entry',word,t,'max distance',float(distance.mid()),'margin positive',margin is not None,flush=True)
            if distance<r:
                return {'tick':t,'distance':str(distance),'positive_margin':margin}
    return {'failure':'not enclosed by tick512'}
if __name__=='__main__':
    report={'model_sha256':hashlib.sha256(raw).hexdigest(),'claim':'width2 fallback only; exact-real maps; failed width5 qualification','proofs':[],'arb_precision':160}
    for word in itertools.product([0,1],repeat=2):
        try:
            result=trial(word)
            if 'k' in result:
                result['entry']=entry(word,result)
        except (ArithmeticError,ValueError) as e:result={'word':list(word),'error':str(e)}
        report['proofs'].append(result)
        (P/'proofs.json').write_text(json.dumps(report,indent=2))
