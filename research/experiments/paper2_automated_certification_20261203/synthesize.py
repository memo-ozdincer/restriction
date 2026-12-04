#!/usr/bin/env python3
"""Numerical proposal + separate exact rational validation of learned grammar boxes."""
from pathlib import Path
from decimal import Decimal, localcontext, ROUND_FLOOR, ROUND_CEILING
from fractions import Fraction as Q
from itertools import product
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import sys,json,time,hashlib,struct,math,os
import numpy as np
HERE=Path(__file__).resolve().parent
EX=HERE.parent
EPS=1e-5; R=1.00002; GRID=10**16
def hashfile(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def grammar(kind,w):
    if kind=='nand':
        values={'L0':0,'L1':1,'G00':1,'G01':1,'G11':0}
        ob={k:np.eye(3,dtype=int)[i] for k,i in [('L0',0),('L1',1),('G00',2),('G01',2),('G11',2)]}
        opts={'L0':[()],'L1':[()]}
        for a,b in product(values,repeat=2):
            k='G'+''.join(map(str,sorted([values[a],values[b]])))
            opts.setdefault(k,[]).append((a,b))
        out={k:[(np.array(w['out'])[:,1]-np.array(w['out'])[:,0],w['ob'][1]-w['ob'][0],v)] for k,v in values.items()}
        Wnear=w['left']
    else:
        values={'L0':0,'L1':1}
        ob={'L0':np.array([0,0,1,0]),'L1':np.array([0,0,1,1])}
        out={'L0':[],'L1':[]}
        opts={'L0':[()],'L1':[()]}
        for a,b,c in product(range(2),repeat=3):
            k=f'B{a}{b}{c}'; s=a+b+c
            values[k]=s//2;ob[k]=np.array([a,b,0,0])
            out[k]=[(w['sum'],w['sum_b'][0],s%2),(w['carry'],w['carry_b'][0],s//2)]
        for a,b,c in product(range(2),repeat=3):
            opts[f'B{a}{b}{c}']=[(k,) for k,v in values.items() if v==c]
        Wnear=w['near']
    return values,ob,opts,out,Wnear
def sample(kind,w):
    H=len(w['bias']); groups={}
    if kind=='nand':
        rng=np.random.default_rng(83193)
        for _ in range(6):
            B=32;N=80;L=16
            tags=np.zeros((B,N,3)); vals=np.empty((B,N),int);code=np.empty((B,N),int)
            vals[:,:L]=rng.integers(2,size=(B,L));code[:,:L]=vals[:,:L]
            tags[:,:L]=np.eye(3)[vals[:,:L]];tags[:,L:,2]=1
            parents=np.array([rng.integers(i,size=2) for i in range(L,N)])
            for i,(a,b) in enumerate(parents,L):
                z=vals[:,a]+vals[:,b]; vals[:,i]=(z!=2); code[:,i]=z+2
            h=np.zeros((B,N,H));bx=tags@w['obs']+w['bias']
            near=np.zeros_like(h)
            for t in range(128):
                near[:,L:]=h[:,parents[:,0]]+h[:,parents[:,1]]
                h=np.tanh(h@w['self']+near@w['left']+bx)
            for i,k in enumerate(['L0','L1','G00','G01','G11']):groups.setdefault(k,[]).append(h[code==i])
    else:
        rng=np.random.default_rng(83194);B=128;N=33;tags=np.zeros((B,N,4));code=np.empty((B,N),int)
        tags[:,1:,:2]=rng.integers(2,size=(B,N-1,2));tags[:,0,2]=1;tags[:,0,3]=rng.integers(2,size=B)
        c=tags[:,0,3].astype(int);code[:,0]=c
        for j in range(1,N):
            a,b=tags[:,j,:2].astype(int).T
            code[:,j]=2+4*a+2*b+c;c=(a+b+c)//2
        h=np.zeros((B,N,H));bx=tags@w['obs']+w['bias'];near=np.zeros_like(h)
        for t in range(128):
            near[:,1:]=h[:,:-1];h=np.tanh(h@w['self']+near@w['near']+bx)
        for i,k in enumerate(['L0','L1']+[f'B{a}{b}{c}' for a,b,c in product(range(2),repeat=3)]):
            groups[k]=[h[code==i]]
    ret={}
    for k,v in groups.items():
        z=np.concatenate(v);assert len(z),(kind,k)
        ret[k]=np.array([z.min(0),z.max(0)])
    return ret
def lin(b,W):
    P=np.maximum(W,0);M=np.minimum(W,0)
    return np.array([b[0]@P+b[1]@M,b[1]@P+b[0]@M])
def margin_num(b,outs):
    m=[]
    for w,c,v in outs:
        l,u=lin(b,w[:,None]).ravel()+c
        m.append(l if v else -u)
    return min(m,default=math.inf)
def synth(kind,w):
    vals,obs,opts,out,N=grammar(kind,w);H=len(w['bias'])
    full=np.array([[-R]*H,[R]*H])
    offs={k:x@w['obs']+w['bias'] for k,x in obs.items()}
    def step(b,k,cs):
        z=lin(b,w['self'])+offs[k]
        if cs:z+=lin(sum(cs),N)
        return np.tanh(z)+np.array([[-EPS],[EPS]])
    def entry(k,base):
        tmax=0
        for cs in opts[k]:
            z=full.copy()
            for t in range(1,201):
                z=step(z,k,[base[c] for c in cs])
                if np.all(z[0]>=base[k][0]) and np.all(z[1]<=base[k][1]):break
            else:return None,cs
            tmax=max(tmax,t)
        return tmax,None
    init=sample(kind,w);B={k:np.clip(b+np.array([[-1e-4],[1e-4]]),-R,R) for k,b in init.items()}
    initialmin=min(margin_num(B[k],out[k]) for k in B)
    best=initialmin
    # Simultaneous monotone closure over every grammar production.
    for t in range(1,101):
        images={}
        for k,b in B.items():
            im=np.stack([step(b,k,[B[c] for c in cs]) for cs in opts[k]])
            images[k]=np.array([im[:,0].min(0),im[:,1].max(0)])
        margins={k:margin_num(b,out[k]) for k,b in B.items() if out[k]}
        best=min(margins.values())
        if all(np.all(im[0]>=B[k][0]) and np.all(im[1]<=B[k][1]) for k,im in images.items()):
            break
        for k,im in images.items():
            B[k]=np.clip(np.array([np.minimum(B[k][0],im[0]-1e-6),np.maximum(B[k][1],im[1]+1e-6)]),-R,R)
    else:return B,dict(stage='closure',sweeps=t,initial_margin=initialmin,proposal_margin=best)
    if best<=0:return B,dict(stage='readout',sweeps=t,initial_margin=initialmin,proposal_margin=best)
    for k in B:
        n,cs=entry(k,B)
        if n is None:return B,dict(stage='entry',failed_class=k,failed_children=cs,sweeps=t,initial_margin=initialmin,proposal_margin=best)
    return B,dict(stage='proposal_ready',sweeps=t,initial_margin=initialmin,proposal_margin=best)
# Proof checker must not use numerical synthesis: exact dyadics, exact rational
# box operations, epsilon-expanded correctly rounded Decimal tanh bounds.
def dyadic(v):
    if isinstance(v,(list,np.ndarray,tuple)):return tuple(dyadic(x) for x in v)
    assert struct.unpack('f',struct.pack('f',float(v)))[0]==float(v)
    return Q(float(v))
def grid(x,up=False):
    a=x*GRID
    return Q(-((-a.numerator)//a.denominator) if up else a.numerator//a.denominator,GRID)
@lru_cache(maxsize=100000)
def tanh_bound(z,up):
    z=2*z
    with localcontext() as c:
        c.prec=70;c.rounding=ROUND_CEILING if up else ROUND_FLOOR
        x=Decimal(z.numerator)/Decimal(z.denominator);y=x.exp()
        e=Q(y.next_plus() if up else y.next_minus())
    return grid((e-1)/(e+1),up)
def add(a,b):return tuple(tuple(x+y for x,y in zip(A,B)) for A,B in zip(a,b))
def mul(b,W):
    l,u=b;out=[]
    for col in zip(*W):
        out.append((sum(min(a*x,z*x) for a,z,x in zip(l,u,col)),sum(max(a*x,z*x) for a,z,x in zip(l,u,col))))
    return tuple(tuple(z) for z in zip(*out))
def shift(b,c):return tuple(tuple(v+x for v,x in zip(r,c)) for r in b)
def contain(a,b):return all(x>=y for x,y in zip(a[0],b[0])) and all(x<=y for x,y in zip(a[1],b[1]))
def proof(kind,W,B,native_zero=False,reach_boxes=None,perturbation="0.00001",global_radius="1.00002"):
    w={k:dyadic(v) for k,v in W.items()}
    vals,obs,opts,_,_=grammar(kind,W)
    Rq=Q(global_radius);e=Q(perturbation);assert e>=0 and Rq>=1+e;H=len(w['bias']);full=((-Rq,)*H,(Rq,)*H)
    # Convert proposal floats to exact decimal endpoints, no rounding toward center.
    B={k:tuple(tuple(Q(str(x)) for x in row) for row in b) for k,b in B.items()}
    if not all(contain(b,full) and all(x<=y for x,y in zip(*b)) for b in B.values()):return dict(proved=False,failed='global')
    N=w['left' if kind=='nand' else 'near'];S=w['self']
    off={k:tuple(sum(Q(int(t))*col[i] for i,t in enumerate(x))+b for col,b in zip(zip(*w['obs']),w['bias'])) for k,x in obs.items()}
    def F(b,k,cs):
        z=mul(b,S)
        if cs:
            q=cs[0]
            for y in cs[1:]:q=add(q,y)
            z=add(z,mul(q,N))
        z=shift(z,off[k])
        return tuple(tuple(tanh_bound(v,bool(i))+(-e if i==0 else e) for v in r) for i,r in enumerate(z))
    def enc(z):return [[str(x) for x in row] for row in z]
    if reach_boxes is not None:
        reach={k:tuple(tuple(Q(str(x)) for x in row) for row in b) for k,b in reach_boxes.items()}
        assert set(reach)==set(B)
        zero=((Q(0),)*H,(Q(0),)*H)
        for k,b in reach.items():
            if not contain(zero,b) or not contain(b,full):return dict(proved=False,failed='reach_initial',class_=k)
            for cs in opts[k]:
                if not contain(F(b,k,[reach[c] for c in cs]),b):return dict(proved=False,failed='reach_invariance',class_=k,children=cs)
    entries=[];margin=[]
    for k,b in B.items():
        if kind=='nand':
            read=[(tuple(row[1]-row[0] for row in w['out']),w['ob'][1]-w['ob'][0],vals[k])]
        elif k[0]=='L':read=[]
        else:
            s=sum(map(int,k[-3:]));read=[(w['sum'],w['sum_b'][0],s%2),(w['carry'],w['carry_b'][0],s//2)]
        for coeff,bias,value in read:
            l,u=[r[0] for r in shift(mul(b,tuple((v,) for v in coeff)),(bias,))]
            m=l if value else -u
            if m<=0:return dict(proved=False,failed='readout',class_=k,margin=str(m))
            margin.append(m)
        for cs in opts[k]:
            ch=[B[c] for c in cs];im=F(b,k,ch)
            if not contain(im,b):return dict(proved=False,failed='invariance',class_=k,children=cs,image=enc(im))
            z=((Q(0),)*H,(Q(0),)*H) if native_zero and not cs else (reach[k] if reach_boxes is not None else full)
            for t in range(1,201):
                z=F(z,k,ch)
                if contain(z,b):break
            else:return dict(proved=False,failed='entry',class_=k,children=cs,image=enc(z))
            entries.append(dict(class_=k,children=cs,ticks=t,invariant_image=enc(im),entry_image=enc(z)))
    # Global box invariant analytically: tanh finite always in [-1,1];
    # e=1e-5 < 2e-5 slack. Initial zero is in box.
    # Generalized scalar rounding bound. Sequential or tree adds and
    # multiplies: gamma(2n) conservative for dot n (including FMA).
    u=Q(1,2**24);eta=Q(1,2**149)
    def re(M):return u*M+eta
    def dot(M,n):return (2*n*u)/(1-2*n*u)*M+4*n*eta
    g=2 if kind=='nand' else 1
    errs=[]
    for j in range(H):
        a=Rq*sum(abs(r[j]) for r in S);ae=dot(a,H)
        b=g*Rq*sum(abs(r[j]) for r in N)
        add_err=re(2*Rq)*sum(abs(r[j]) for r in N) if g==2 else 0
        be=add_err+dot(b+add_err,H)
        o=max(sum(abs(int(x[i])*w['obs'][i][j]) for i in range(len(x)))+abs(w['bias'][j]) for x in obs.values())
        oe=dot(o,len(w['obs']))+re(o+dot(o,len(w['obs'])))
        e1=re(a+ae+b+be);e2=re(a+ae+b+be+e1+o+oe)
        errs.append(ae+be+oe+e1+e2)
    read_err=[]
    if kind=='nand':
        for j in range(2):
            m=Rq*sum(abs(row[j]) for row in w['out']);de=dot(m,H);read_err.append(de+re(m+de+abs(w['ob'][j])))
        read_margin=min(margin)-sum(read_err)
    else:
        for key in ('sum','carry'):
            m=Rq*sum(abs(x) for x in w[key]);de=dot(m,H);read_err.append(de+re(m+de+abs(w[key+'_b'][0])))
        read_margin=min(margin)-max(read_err)
    return dict(proved=True,entries=entries,minimum_margin_exact=str(min(margin)),minimum_margin=float(min(margin)),
        source_ticks=max(r['ticks'] for r in entries if r['class_'][0]=='L'),
        gate_ticks=max(r['ticks'] for r in entries if r['class_'][0]!='L'),max_affine_fp32_error=float(max(errs)),
        remaining_tanh_budget=float(e-max(errs)),direct_machine_logit_margin=float(read_margin),
        machine_corollary_possible=bool(max(errs)<e and read_margin>0),scope='exact real tanh plus 1e-5 per-coordinate error; machine direct argmax conditional on stated scalar rounding and tanh budget, no empirical libm proof')
def run_one(pair):
    kind,p=pair; p=Path(p);start=time.monotonic();r=json.loads(p.read_text())
    w={k:np.asarray(v,dtype='d') for k,v in r['weights'].items()}
    if kind=='nand':emp=r['eval']['irregular-256']['greedy']==64 and r['eval']['full-3']['greedy']==128
    else:emp=r['eval']['32-random']['64']['greedy']==512
    B,diag=synth(kind,w);report=dict(kind=kind,panel=p.name,source=str(p.relative_to(EX)),source_sha=hashfile(p),empirical_qualified=emp,width=len(w['bias']),mode=r.get('mode',r.get('config',{}).get('mode')),proposal={k:b.tolist() for k,b in B.items()},diagnostics=diag)
    if diag['stage']=='proposal_ready':report['proof']=proof(kind,w,B)
    else:report['proof']=dict(proved=False,failed='synthesis_'+diag['stage'])
    report['seconds']=time.monotonic()-start
    return report
def main():
    a=EX/'noise_capacity_comparison/results';b=EX/'noise_addition_selected/results'
    pairs=[('nand',a/f'nand-{s}-{m}-h{h}-u0.json') for h,s,m in product((2,4,8,16,32),(42,43,44),('fixed','noise30','ce','ce_noise'))]+[('nand',a/f'nand-{s}-noise10-h16-u0.json') for s in (42,43,44)]
    pairs += [('addition',b/f'{m}-{s}.json') for m,s in product(('fixed','noise10','noise30','logit'),range(3))]
    assert len(pairs)==75 and all(p.exists() for _,p in pairs)
    p=a/'nand-42-noise30-h2-u0.json';r=json.loads(p.read_text());w={k:np.asarray(v,dtype='d') for k,v in r['weights'].items()}
    old=json.loads((EX/'noise_nand_timing_certificate/certificate.json').read_text())
    assert hashfile(p)==old['checkpoint_sha256']
    control=proof('nand',w,old['boxes']);assert control['proved']
    (HERE/'manual_positive_control.json').write_text(json.dumps(control,indent=2)+'\n')
    dst=HERE/'results';dst.mkdir(exist_ok=True)
    with ProcessPoolExecutor(max_workers=6) as pool:
        for result in pool.map(run_one,pairs):
            f=dst/(result['kind']+'-'+result['panel']);f.write_text(json.dumps(result,indent=2)+'\n')
            print(result['kind'],result['panel'],result['diagnostics']['stage'],result['proof']['proved'],flush=True)
if __name__=='__main__':main()
