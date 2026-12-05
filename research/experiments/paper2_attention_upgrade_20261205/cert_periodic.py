import numpy as np, pathlib, json, sys, math, time
from certify_base import *
from diagnostics import panel, batchstep
import certify_base as base

def amatrix(a):
    return arb_mat(len(a),len(a[0]),[v for row in a for v in row])
def maxsum(A):
    return maxball(sum(A[i,j].abs_upper() for j in range(A.ncols())) for i in range(A.nrows()))
def subblock(A,r,c):
    return arb_mat(H,H,[A[r+i,c+j] for i in range(H) for j in range(H)])
def localJ(h,x,w):
    out=[]
    for i in range(len(h)):
        if i==0:
            J=jac([h[0]],[x[0]],w);out.append({0:J})
        else:
            J=jac(h[i-1:i+1],x[i-1:i+1],w)
            out.append({i:subblock(J,H,H),i-1:subblock(J,H,0)})
    return out
def normblocks(J):
    # exact upper bound over all row sums, all block rows.
    return maxball(sum(A[r,c].abs_upper() for A in row.values() for c in range(H)) for row in J for r in range(H))
def diffnorm(A,B):
    return normblocks([{k:a-row2[k] for k,a in row.items()} for row,row2 in zip(A,B)])
def identity(n):
    I=arb_mat(H,H,[int(i==j) for i in range(H) for j in range(H)])
    return [{i:I} for i in range(n)]
def mul(A,B):
    out=[]
    for row in A:
        z={}
        for i,a in row.items():
            for j,b in B[i].items():
                p=a*b
                z[j]=z[j]+p if j in z else p
        out.append(z)
    return out
def powers(J,K):
    A=[identity(len(J[0])),identity(len(J[0]))]
    n=[[arb(1)],[arb(1)]]
    for t in range(1,K+1):
        for s in (0,1):
            A[s]=mul(J[(s+t-1)%2],A[s])
            n[s].append(normblocks(A[s]))
        if t%2==0 and n[0][t]<arb('0.25'):
            return n
    return n
def prove(word,centers,maxK=256):
    ctx.prec=192; w=const();x=enc(word,w)
    C=[[[exact(v) for v in row] for row in center] for center in centers]
    J=[localJ(c,x,w) for c in C]
    delta=[maxball(abs(a-b).abs_upper() for a,b in zip(flat(step(C[s],x,w)),flat(C[1-s]))) for s in (0,1)]
    print('nominal',word,'delta',float(delta[0].mid()),float(delta[1].mid()),'J0,J1',*[float(normblocks(j).mid()) for j in J],flush=True)
    ns=powers(J,maxK);K=len(ns[0])-1
    print('powers',K,'tail0',float(ns[0][-1].mid()),'max',max(map(lambda a:float(a.mid()),ns[0])),flush=True)
    if not any(ns[0][k]<1 for k in range(2,K+1,2)):
        return {'failure':'no nominal contraction','norms':[[str(a) for a in n] for n in ns]}
    attempts=[]
    for rs in ('1e-6','1e-7','1e-8','1e-9','1e-10'):
        R=arb(rs)
        try:
            M=[min_margin(balls(c,R),word,w) for c in C]
            E=[diffnorm(localJ(balls(c,R),x,w),J[s]) for s,c in enumerate(C)]
        except (ArithmeticError,ValueError) as e:
            attempts.append(dict(R=rs,error=str(e)));continue
        print('radius',rs,'deltaJ',*[float(e.mid()) for e in E],flush=True)
        # r rational decimal candidate from numerical nominal max; check actual equations irrespective.
        r0=float(R.mid())/(2*max(float(v.mid()) for v in ns[0]))
        rstr=f'{r0:.17g}';r=arb(rstr)
        for epss in ('1e-10','1e-12','1e-14','0'):
            eps=arb(epss)
            B=[r]
            for t in range(1,K+1):
                bt=ns[0][t]*r+sum(ns[(j+1)%2][t-j-1]*(delta[j%2]+eps+E[j%2]*B[j]) for j in range(t))
                B.append(bt)
                if not bt<R:break
                if t%2==0 and bt<r:
                    return dict(word=word,centers=np.asarray(centers).tolist(),K=t,R=rs,r=rstr,epsilon=epss,delta=list(map(str,delta)),E=list(map(str,E)),nominal_norms=[[str(a) for a in n[:t+1]] for n in ns],maxbound=str(maxball(B)),return_bound=str(bt),margins=list(map(str,M)),attempts=attempts)
            attempts.append(dict(R=rs,r=rstr,epsilon=epss,checked=len(B)-1,last=str(B[-1])))
    return dict(failure='no return',attempts=attempts)
def verify_entry(p,prec=8192):
    ctx.prec=prec;w=const();word=p['word'];x=enc(word,w);h=x
    C=[ [ [exact(v) for v in row] for row in c ] for c in p['centers']]
    r=arb(p['r'])
    for t in range(1,513):
        h=step(h,x,w)
        if t in (32,64,128,192,256,384,512):
            d=maxball(abs(a-b).abs_upper() for a,b in zip(flat(C[0]),flat(h)))
            print('entry',t,float(d.mid()),flush=True)
            if d<r:return dict(tick=t,distance=str(d),prec=prec)
    return dict(failure='native entry not enclosed',prec=prec)
def getphases(b):
    x=nenc(b);h=x.copy()
    for _ in range(512):h=nstep(h,x,weights)
    h1=nstep(h,x,weights)
    return [h.tolist(),h1.tolist()]
if __name__=='__main__':
    i=int(sys.argv[2]);b=panel()[i].astype(int).tolist();start=time.time()
    try:
        q=prove(b,getphases(b))
        if 'K'in q:
            print('RETURN PASS',i,q['K'],q['R'],q['r'],q['epsilon'],flush=True)
            q['entry']=verify_entry(q)
    except (ArithmeticError,ValueError,OverflowError) as e:
        q=dict(failure=str(e))
    q['model_sha256']=hashlib.sha256(raw).hexdigest();q['seconds']=time.time()-start
    (P/f'proof-{i}.json').write_text(json.dumps(q,indent=2))
    print('DONE',i,q.get('entry',q.get('failure')),q['seconds'],flush=True)
