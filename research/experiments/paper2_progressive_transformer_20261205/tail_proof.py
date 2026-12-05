"""Arb exact local wave certificate; numeric candidates never used as validation."""
from wrong_prefix import *
from pathlib import Path
from itertools import chain
import numpy as np
# model loaded by wrong_prefix from argv[1], shared exact functions.
JBOUND=64; PPHASE=32; KRETURN=8; PREFIX=tuple(map(int,sys.argv[2])); assert len(PREFIX)==2
ctx.prec=192; ww=const(); HN=H

def num_x(word):return nenc(word)
def lo(v):return float(v.lower())
def hi(v):return float(v.upper())
def arr(v):return np.asarray([[float(x.mid()) for x in r] for r in v])
def absrows(M,rs):
    return [sum(M[i,j].abs_upper()*rs[j] for j in range(M.ncols())) for i in range(M.nrows())]
def normM(M):return maxball(sum(M[i,j].abs_upper() for j in range(M.ncols())) for i in range(M.nrows()))
def zeroM():return arb_mat(H,H)
def eyeM():return arb_mat(H,H,[int(i==j) for i in range(H) for j in range(H)])

# Evals and Jacobians of relevant local cell. Pred and self are independent.
def local(hlist,xlist,w=ww):
    return step(hlist,xlist,w)[-1]
def local_jac(hlist,xlist,w=ww):
    # compute only final row, full left and self columns
    D=len(hlist)*H
    jet=[[Jet(a,arb_mat(1,D,[int(i==j*H+k) for i in range(D)])) for k,a in enumerate(row)] for j,row in enumerate(hlist)]
    out=local(jet,xlist,w)
    mat=arb_mat(H,D,[a.d[0,i] for a in out for i in range(D)])
    A=arb_mat(H,H,[mat[i,D-H+k] for i in range(H) for k in range(H)])
    B=arb_mat(H,H,[mat[i,k] for i in range(H) for k in range(H)]) if D==2*H else zeroM()
    return A,B
def E(x):return [exact(v) for v in x]
def V(x,R):
    return [a+arb(0,r) for a,r in zip(E(x),R)]
def absvec(v):return [x.abs_upper() for x in v]
def normv(v):return maxball(absvec(v))
def margin(box,j=JBOUND):
    z=read([box],ww)[0]
    m=z if sum(PREFIX[:j+1])%2 else -z
    if not m>0:raise ArithmeticError('output not strictly correct')
    return m
def xlocal(flag):
    return E((np.array([0.,flag])@weights['enc.weight'].T+weights['enc.bias']))
# IMPORTANT encoding exact, not rounded numerical center:
def ex(flag):return linear([arb(0),arb(flag)],ww['enc.weight'],ww['enc.bias'])
X0=ex(0); X1=ex(1)
def xt(j):return linear([arb(PREFIX[j] if j<len(PREFIX) else 0),arb(j==0)],ww['enc.weight'],ww['enc.bias'])
def xl(j):return [xt(j)] if j==0 else [xt(j-1),xt(j)]

def num_trajectory(L=192,T=350):
    word=PREFIX+(0,)*(L-len(PREFIX));x=nenc(word);h=x.copy();ph=np.empty((PPHASE+KRETURN,L,H))
    for t in range(1,T+1):
        h=nstep(h,x,weights)
        for j in range(max(JBOUND,t-(PPHASE+KRETURN-1)),min(t,L-1)+1):ph[t-j,j]=h[j]
    return h,ph[:,L-1].copy()
def homogeneous_numeric():
    # Use unreset input at both cells; equality of both hidden values.
    x=np.array([0.,0.])@weights['enc.weight'].T+weights['enc.bias'];h=x.copy()
    for _ in range(256):h=nstep(np.stack([h,h]),np.stack([x,x]),weights)[1]
    return h
def hom_step(h):return local([h,h],[X0,X0])
def hom_cert():
    c=homogeneous_numeric();C=E(c)
    residual=normv([a-b for a,b in zip(hom_step(C),C)])
    for Rs in ('1e-10','1e-9','1e-8'):
        R=arb(Rs);r=R/4;outer=V(c,[R]*H);A,B=local_jac([outer,outer],[X0,X0]);D=A+B
        norms=[arb(1)];M=D
        for _ in range(16):norms.append(normM(M));M=D*M
        for k in (2,4,8,16):
            e=[norms[t]*r+residual*sum(norms[:t]) for t in range(1,k+1)]
            if not (all(v<R for v in e) and e[-1]<r):continue
            # exact homogeneous native entry at JBOUND-1; no added perturbation
            ctx.prec=4096;w=const();xx=linear([arb(0),arb(0)],w['enc.weight'],w['enc.bias']);h=xx
            for _ in range(JBOUND-1):h=local([h,h],[xx,xx],w)
            dist=normv([a-b for a,b in zip(h,E(c))]);ctx.prec=192
            if not dist<r:continue
            z=read([outer],ww)[0]
            assert z>0
            return {'center':c.tolist(),'R':Rs,'r':str(r),'K':k,'native_entry':JBOUND-1,'distance':str(dist),'return':str(e[-1]),'wrong_margin':str(z.lower()),'norms':[str(n) for n in norms[:k+1]],'delta':str(residual)}
    raise ArithmeticError('homogeneous certificate fails')

def stationary(center):
    # first JBOUND centers, then identical bulk extension. Use JBOUND+KRETURN+1 profile for local cones.
    centers=np.vstack([center[:JBOUND],np.repeat(center[-1][None],KRETURN+1,axis=0)])
    for Rs in ('1e-5','1e-4','1e-6','1e-7','1e-8'):
        R=arb(Rs);r=R/4;A=[];B=[];delta=[];margins=[]
        try:
            for j,c in enumerate(centers):
                hs=[E(c)] if j==0 else [E(centers[j-1]),E(c)]
                us=[[v+arb(0,R) for v in a] for a in hs]
                X=xl(j);a,b=local_jac(us,X);A.append(a);B.append(b)
                delta.append(normv([v-u for v,u in zip(local(hs,X),E(c))]));margins.append(margin(us[-1],j))
        except ArithmeticError as e:
            print('stationary outer error',Rs,str(e));continue
        cprev=[[eyeM()] for j in range(len(centers))];norms=[arb(1)]
        for k in range(1,KRETURN+1):
            out=[]
            for j in range(len(centers)):
                row=[]
                for d in range(k+1):
                    p=A[j]*cprev[j][d] if d<k else zeroM()
                    q=B[j]*cprev[j-1][d-1] if j and d>0 else zeroM()
                    row.append(p+q)
                out.append(row)
            cprev=out
            norms.append(maxball(sum(block[i,h].abs_upper() for block in row for h in range(H)) for row in out for i in range(H)))
        d=maxball(delta);dist=[norms[t]*r+d*sum(norms[:t]) for t in range(1,KRETURN+1)]
        print('stationary',Rs,'M8',float(norms[-1].upper()),'delta',float(d.upper()),'r',float(r.mid()),'return',float(dist[-1].upper()),flush=True)
        if all(v<R for v in dist) and dist[-1]<r:
            return {'centers':centers.tolist(),'R':Rs,'r':str(r),'K':KRETURN,'norms':[str(n) for n in norms],'delta':str(d),'distances':[str(v) for v in dist],'margin':str(minball(margins).lower())}
    raise ArithmeticError('stationary certificate fails')
def boundary():
    ctx.prec=4096;w=const();word=PREFIX+(0,)*(JBOUND-len(PREFIX));x=enc(word,w);h=x;seq=[h]
    for _ in range(JBOUND+PPHASE+KRETURN):
        h=step(h,x,w);seq.append(h)
    ctx.prec=192
    return seq

def phase_tube(hom,station,ph,bound):
    # p=0 requires prewave self in outer; predecessor also p=0. Need exact closure radius vector.
    prev=np.asarray(hom['center']);rp=np.full(H,np.nextafter(float(hom['R']),np.inf));assert all(exact(v)>arb(hom['R']) for v in rp)
    centers=station['centers'];stationr=arb(station['R'])/4;results=[]
    for p,c in enumerate(ph):
        a0,b0=local_jac([E(c),E(prev)],[X0,X0]);A0=np.array([[float(a0[i,j].abs_upper()) for j in range(H)]for i in range(H)])
        B0=np.array([[float(b0[i,j].abs_upper()) for j in range(H)]for i in range(H)])
        d=np.array([float(v.abs_upper()) for v in [a-b for a,b in zip(local([E(c),E(prev)],[X0,X0]),E(c))]])
        boundaryd=np.array([float((a-b).abs_upper()) for a,b in zip(bound[JBOUND-1+p][-1],E(c))])
        # numeric radius proposal, strict validation below
        rad=np.linalg.solve(np.eye(H)-B0,A0@rp+d+boundaryd+1e-14)
        rad=np.maximum(rad,boundaryd)*1.1+1e-14
        for attempt in range(16):
            rr=[exact(float(q)) for q in rad];pr=[exact(float(q)) for q in rp]
            A,B=local_jac([V(c,rr),V(prev,pr)],[X0,X0])
            delta=absvec([a-b for a,b in zip(local([E(c),E(prev)],[X0,X0]),E(c))])
            u=[x+y+z for x,y,z in zip(absrows(A,pr),absrows(B,rr),delta)]
            bd=[(a-b).abs_upper() for a,b in zip(bound[JBOUND-1+p][-1],E(c))]
            if all(v<r for v,r in zip(u,rr)) and all(v<r for v,r in zip(bd,rr)):break
            rad=np.maximum(rad*1.01,np.array([max(float(x.upper()),float(y.upper())) for x,y in zip(u,bd)])*1.1+1e-14)
        else:raise ArithmeticError(f'phase {p} local inclusion failed, radius {rad}')
        if p>=PPHASE:
            if not all((a-b).abs_upper()<stationr for a,b in zip(V(c,rr),E(centers[-1]))):
                raise ArithmeticError(f'phase {p} not inside stationary inner region')
            mar=str(margin(V(c,rr)).lower())
        else:mar=None
        print('phase',p,'radius',rad.max(),'margin',mar,flush=True)
        results.append({'p':p,'center':c.tolist(),'radius':rad.tolist(),'image_radius':[str(v) for v in u],'boundary_distance':[str(v) for v in bd],'margin':mar})
        prev=c;rp=rad
    # first J boundary cells inside r K consecutive ticks
    for t in range(JBOUND+PPHASE,JBOUND+PPHASE+KRETURN):
        for j in range(JBOUND):
            if not normv([a-b for a,b in zip(bound[t][j],E(centers[j]))])<stationr:
                raise ArithmeticError(f'boundary tail {t},{j} not in stationary inner')
    return results

def main():
    report={'source_sha256':hashlib.sha256(raw).hexdigest(),'scope':f'words beginning {PREFIX} continuing with any number of zeros; first-only reset, exact-real native, no disturbances','J':JBOUND,'P':PPHASE,'K':KRETURN}
    out=Path('tail-proof-'+sys.argv[2]+'.json')
    c,ph=num_trajectory()
    try:
        h=hom_cert();report['prewave']=h;print('prewave verified',h,flush=True)
    except ArithmeticError as e:
        report['prewave_failure']=str(e);print(str(e),flush=True)
    try:
        s=stationary(c);report['stationary']=s;print('stationary verified, R=',s['R'],flush=True)
    except ArithmeticError as e:
        report['stationary_failure']=str(e);print(str(e),flush=True)
    out.write_text(json.dumps(report,indent=2))
    if 'prewave' in report and 'stationary' in report:
        try:
            bd=boundary();report['phases']=phase_tube(h,s,ph,bd)
            report['native_arbitrary_width']=True
        except ArithmeticError as e:
            report['phase_failure']=str(e);print('phase fail',str(e),flush=True)
    out.write_text(json.dumps(report,indent=2))
if __name__=='__main__':main()
