"""Read fixed serialized candidates and recheck exact theorem at 256/4096-bit precision."""
import wave_proof as q
from wave_proof import *
import sys,copy
def check(data):
    assert data['source_sha256']==hashlib.sha256(raw).hexdigest() and data['native_arbitrary_width']
    assert data['J']==JBOUND and data['P']==PPHASE and data['K']==KRETURN
    ctx.prec=256
    hom=data['prewave'];c=np.asarray(hom['center']);R=arb(hom['R']);r=R/4;k=hom['K'];C=E(c)
    outer=V(c,[R]*H);A,B=local_jac([outer,outer],[X0,X0]);D=A+B
    norms=[arb(1)];M=D
    for _ in range(k):norms.append(normM(M));M=D*M
    delta=normv([a-b for a,b in zip(hom_step(C),C)])
    ds=[norms[t]*r+delta*sum(norms[:t]) for t in range(1,k+1)]
    assert all(v<R for v in ds) and ds[-1]<r and read([outer],ww)[0]>0
    ctx.prec=4096;w=const();xx=linear([arb(0),arb(0)],w['enc.weight'],w['enc.bias']);h=xx
    for _ in range(JBOUND-1):h=local([h,h],[xx,xx],w)
    assert normv([a-b for a,b in zip(h,E(c))])<arb(hom['R'])/4
    ctx.prec=256
    sta=data['stationary'];centers=np.asarray(sta['centers']);R=arb(sta['R']);r=R/4
    assert sta['K']==KRETURN and centers.shape==(JBOUND+KRETURN+1,H)
    assert np.array_equal(centers[JBOUND:],np.repeat(centers[-1][None],KRETURN+1,axis=0))
    A=[];B=[];delta=[];margins=[]
    for j,c in enumerate(centers):
        hs=[E(c)] if j==0 else [E(centers[j-1]),E(c)]
        us=[[v+arb(0,R) for v in a] for a in hs]
        a,b=local_jac(us,xl(j));A.append(a);B.append(b)
        delta.append(normv([v-u for v,u in zip(local(hs,xl(j)),E(c))]));margins.append(margin(us[-1]))
    prev=[[eyeM()] for _ in centers];norms=[arb(1)]
    for k in range(1,KRETURN+1):
        cur=[]
        for j in range(len(centers)):
            row=[]
            for d in range(k+1):
                z=A[j]*prev[j][d] if d<k else zeroM()
                if j and d: z=z+B[j]*prev[j-1][d-1]
                row.append(z)
            cur.append(row)
        prev=cur
        norms.append(maxball(sum(M[i,e].abs_upper() for M in row for e in range(H)) for row in cur for i in range(H)))
    d=maxball(delta);dist=[norms[t]*r+d*sum(norms[:t]) for t in range(1,KRETURN+1)]
    assert all(v<R for v in dist) and dist[-1]<r
    # exact finite boundary prefix trace from native encoding. Right causality means prefix independent of width.
    bd=boundary();ctx.prec=256
    rp=[arb(hom['R'])]*H;cp=np.asarray(hom['center'])
    phases=data['phases'];assert len(phases)==PPHASE+KRETURN
    for p,bx in enumerate(phases):
        assert bx['p']==p
        c=np.asarray(bx['center']);rr=[exact(v) for v in bx['radius']]
        A,B=local_jac([V(c,rr),V(cp,rp)],[X0,X0])
        delta=absvec([a-b for a,b in zip(local([E(c),E(cp)],[X0,X0]),E(c))])
        U=[a+b+c for a,b,c in zip(absrows(A,rp),absrows(B,rr),delta)]
        bdist=absvec([a-b for a,b in zip(bd[JBOUND-1+p][-1],E(c))])
        assert all(u<r0 for u,r0 in zip(U,rr)) and all(v<r0 for v,r0 in zip(bdist,rr)),('phase',p)
        if p>=PPHASE:
            assert all((a-b).abs_upper()<r for a,b in zip(V(c,rr),E(centers[-1]))),('phase inner',p)
            assert margin(V(c,rr))>0
        cp=c;rp=rr
    for t in range(JBOUND+PPHASE,JBOUND+PPHASE+KRETURN):
        for j in range(JBOUND):
            assert normv([a-b for a,b in zip(bd[t][j],E(centers[j]))])<r
    return {'verified':True,'scope':data['scope'],'J':JBOUND,'P':PPHASE,'K':KRETURN,'stationary_K_norm_upper':float(norms[-1].upper()),'stationary_margin_lower':float(minball(margins).lower()),'stationary_return_upper':float(dist[-1].upper()),'stationary_inner':float(r.mid())}

p=json.loads(Path(sys.argv[2]).read_text())
result=check(p)
# Corrupt phase at p0: impossible zero-radius singleton, must fail independent verifier.
bad=copy.deepcopy(p);bad['phases'][0]['radius']=[0.0]*H
try:check(bad)
except (AssertionError,ArithmeticError):result['negative_control']='zero radius phase0 rejected'
else:raise AssertionError('invalid certificate accepted')
Path('wave-proof-replay.json').write_text(json.dumps(result,indent=2));print(result)
