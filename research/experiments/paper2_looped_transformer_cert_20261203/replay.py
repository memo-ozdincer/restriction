"""No synthesis or candidate choices: check stored center/radii/period with
higher precision; verify exact entry and a stronger registered disturbance
bound, test fail-closed on deliberately invalid return period."""
import json,hashlib,copy,sys,itertools
import certify
from certify import P,raw,ctx,arb,arb_mat,exact,const,enc,jac,step,flat,maxball,minball,norm,min_margin,balls,read
def verify(cert,eps):
    ctx.prec=256
    w=const();word=cert['word'];x=enc(word,w)
    c=[[exact(v) for v in row] for row in cert['center']]
    r=arb(cert['R'])*arb(cert['r_factor']);R=arb(cert['R']);k=cert['k']
    z=step(c,x,w);delta=maxball(abs(a-b).abs_upper() for a,b in zip(flat(c),flat(z)))
    J0=jac(c,x,w)
    if certify.RELUKINKS !=0:raise ArithmeticError("ambiguous center ReLU")
    one_low=maxball(sum(J0[i,j].abs_lower() for j in range(J0.ncols())) for i in range(J0.nrows()))
    if not one_low>1:raise ArithmeticError('one-step expansion lower bound not strict')
    outer=balls(c,R); margin=min_margin(outer,word,w)
    J=jac(outer,x,w);C=J
    outer_kinks=certify.RELUKINKS
    n=[arb(1)]
    for _ in range(k):
        n.append(norm(C)); C=J*C
    error=[n[t]*r+(delta+eps)*sum(n[:t]) for t in range(1,k+1)]
    if not (n[k]<1 and all(e<R for e in error) and error[-1]<r):raise ArithmeticError('return bound does not close')
    # entry bound no disturbances until entry; continuation allows eps
    ctx.prec=4096
    w=const();x=enc(word,w);h=x
    c=[[exact(v) for v in row] for row in cert['center']]
    for t in range(cert['entry']['tick']):
        h=step(h,x,w)
    distance=maxball(abs(a-b).abs_upper() for a,b in zip(flat(c),flat(h)))
    r=arb(cert['R'])*arb(cert['r_factor'])
    if not distance<r:raise ArithmeticError('native entry does not close')
    # Bounds shown conservatively as strings rounded by Arb; replay does not trust them.
    ctx.prec=160
    return {'word':word,'k':k,'r':str(r),'R':str(R),'entry_tick':t+1,'entry_distance':str(distance),
            'epsilon':str(eps),'one_step_lower':str(one_low),'return_norm':str(n[k]),
            'return_error':str(error[-1]),'max_transient_error':str(maxball(error)),'strict_head_margin':str(margin.lower()),'center_ambiguous_relus':0,'outer_ambiguous_relus':outer_kinks}
if __name__=='__main__':
    p=json.loads((P/'proofs.json').read_bytes())
    assert p['model_sha256']==hashlib.sha256(raw).hexdigest()
    assert len(p['proofs'])==4 and {tuple(q['word']) for q in p['proofs']}=={(0,0),(0,1),(1,0),(1,1)}
    out=[]
    for cert in p['proofs']:
        result=verify(cert,arb('1e-10'))
        out.append(result)
        print(result['word'],result['k'],result['entry_tick'],result['one_step_lower'],result['return_norm'],result['return_error'],result['strict_head_margin'],flush=True)
    negative=copy.deepcopy(p['proofs'][0]);negative['k']=1
    try:verify(negative,arb('0'))
    except ArithmeticError as e:
        print('negative rejected',e,flush=True);negative_result=str(e)
    else:raise AssertionError('invalid period accepted')
    (P/'replay.json').write_text(json.dumps({'proofs':out,'negative':negative_result,'model_sha256':p['model_sha256']},indent=2))

    ctx.prec=1024;w=const();a=[]
    for word in itertools.product([0,1],repeat=2):
        x=enc(word,w);h=x
        for _ in range(12):h=step(h,x,w)
        a.append([float(v.mid()) for v in read(h,w)])
    (P/'singleton_audit.json').write_text(json.dumps(a,indent=2))
