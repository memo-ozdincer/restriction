from pathlib import Path
from fractions import Fraction as Q
import sys, json, hashlib, gzip, struct, itertools, os, time
import numpy as np
ROOT=Path(__file__).resolve().parent
EXP=ROOT.parents[1]
sys.path.insert(0,str(EXP/'noise_nand_timing_certificate'))
import timing,certificate as cert

def dep_cert(ch,V):
    d=np.ones_like(V)
    for i,(a,b) in enumerate(ch):
        if a<0: continue
        # True iff one child false. Both children true require conjunction.
        da,db=d[:,a],d[:,b]
        d[:,i]=1+np.where(V[:,a]==0,np.where(V[:,b]==0,np.minimum(da,db),da),np.where(V[:,b]==0,db,np.maximum(da,db)))
    return d

def replay(bank,policy,record):
    r=json.loads(policy.read_text()); arc=json.loads(record.read_text())
    assert hashlib.sha256(policy.read_bytes()).hexdigest()==arc['policy_sha256'], (policy,record)
    w={k:np.array(v,'f') for k,v in r['weights'].items()}
    ch,o,x,V,dep,m=timing.bank(bank);assert m==arc['meta']
    n=len(ch);H=len(w['bias']);ix=np.flatnonzero(ch[:,0]>=0);a,b=ch[ix].T
    M=w['left'] if 'left' in w else w['near']; rows=[]
    d=dep_cert(ch,V)
    for rr in arc['rows']:
        s=rr['start'];B=rr['n'];xx=x[s:s+B];y=V[s:s+B];h=np.zeros((B,n,H),'f');bx=xx@w['obs']+w['bias']
        last=np.zeros((B,n),int); first=np.zeros((B,n),int)
        for t in range(1,arc['extended']+1):
            near=np.zeros_like(h);near[:,ix]=h[:,a]+h[:,b];h=np.tanh(h@w['self']+near@M+bx)
            logits=h@w['out']+w['ob']
            if logits.ndim==2:p=np.exp(-np.logaddexp(0.,-logits))>.5
            else:
                zz=logits-logits.max(axis=-1,keepdims=True);pp=np.exp(zz);pp/=pp.sum(axis=-1,keepdims=True);p=pp.argmax(-1)
            err=p!=y;last[err]=t;first[(first==0)&~err]=t
            oe=err[:,o].sum(1);ge=err[:,ix].sum(1)
            # Compare entire tick series, not only the final selected cases.
            assert [int(oe.sum()),int((oe==0).sum()),int(ge.sum()),int((ge==0).sum())]==rr['series'][t-1], (policy,bank,s,t)
        for j in range(B):rows.append(dict(operand=s+j,truth=y[j].tolist(),certificate_depth=d[s+j].tolist(),first=first[j].tolist(),last_wrong=last[j].tolist()))
    return dict(bank=bank,policy=policy.name,policy_sha256=arc['policy_sha256'],source_record_sha256=hashlib.sha256(record.read_bytes()).hexdigest(),meta=m,end=arc['extended'],children=ch.tolist(),outputs=o.tolist(),depth=dep.tolist(),rows=rows)

def q(x):
    if isinstance(x,list):return tuple(q(y) for y in x)
    assert struct.unpack('f',struct.pack('f',float(x)))[0]==float(x)
    return Q(float(x))

def interval(policy):
    W={k:q(v) for k,v in json.loads(policy.read_text())['weights'].items()};out=[]
    d=tuple((row[1]-row[0],) for row in W['out'])
    for k in ('L0','G11'):
        z=cert.FULL;seen=[]
        for t in range(1,51):
            z=cert.step(W,z,2,[cert.B[k],cert.FULL]);read=cert.addconst(cert.boxlin(z,d),(W['ob'][1]-W['ob'][0],));inv=cert.contained(cert.step(W,z,2,[cert.B[k],cert.FULL]),z)
            seen.append(dict(t=t,box=cert.floats(z),readout=cert.floats(read),invariant=inv))
        out.append(dict(known=k,iterations=seen))
    return out

def summarize(panel):
    ch=np.array(panel['children']);a,b=ch[ch[:,0]>=0].T;ix=np.flatnonzero(ch[:,0]>=0);truth=np.array([r['truth'] for r in panel['rows']]);last=np.array([r['last_wrong'] for r in panel['rows']]);settle=last+1;ok=last<panel['end'];depth=np.array(panel['depth'])+1;certd=np.array([r['certificate_depth'] for r in panel['rows']]);
    both=ok[:,ix]&ok[:,a]&ok[:,b];control=truth[:,ix]==1
    latest=np.maximum(settle[:,a],settle[:,b]);earliest=np.minimum(settle[:,a],settle[:,b]);earliest_zero=np.minimum(np.where(truth[:,a]==0,settle[:,a],10**9),np.where(truth[:,b]==0,settle[:,b],10**9))
    early=(settle[:,ix]<latest)&both&control
    # Require at least one zero child settled, other late; no claim of strictly causal proof.
    between=early&(settle[:,ix]>earliest_zero)
    def corr(a,b):return float(np.corrcoef(a,b)[0,1]) if len(a)>1 and np.std(a)>0 and np.std(b)>0 else None
    good=ok[:,ix];D=np.broadcast_to(depth,settle.shape)[:,ix]
    # Within-node paired differences across the entire fixed operand bank; controls static structural identity.
    ds=[];dc=[]
    for i,j in itertools.combinations(range(len(settle)),2):
        g=good[i]&good[j];ds.extend((settle[i,ix]-settle[j,ix])[g].tolist());dc.extend((certd[i,ix]-certd[j,ix])[g].tolist());
    examples=[]
    for i,j in zip(*np.where(between)):
        examples.append(dict(operand=int(i),gate=int(ix[j]),children=[int(a[j]),int(b[j])],child_truth=truth[i,[a[j],b[j]]].tolist(),settled=[int(settle[i,a[j]]),int(settle[i,b[j]]),int(settle[i,ix[j]])],depth=depth[[a[j],b[j],ix[j]]].tolist(),certificate=certd[i,[a[j],b[j],ix[j]]].tolist()))
    examples.sort(key=lambda z:max(z['settled'][:2])-z['settled'][2],reverse=True)
    return dict(policy=panel['policy'],bank=panel['bank'],settled=int(good.sum()),total=int(good.size),control_both_settled=int((both&control).sum()),early_before_one_child=int(early.sum()),after_one_zero_before_other=int(between.sum()),corr_structural=corr(settle[:,ix][good],D[good]),corr_certificate=corr(settle[:,ix][good],certd[:,ix][good]),paired_corr=corr(ds,dc),examples=examples[:5])

if __name__=='__main__':
    st=time.monotonic(); C=EXP/'noise_capacity_comparison/results'; O=EXP/'noise_generalization_panel/results/noise_nand_tree/results'; T=EXP/'noise_nand_timing_certificate/results'
    ps=[(C/f'nand-42-{m}-h2-u0.json',f'nand-42-{m}-h2-u0.json') for m in ('noise30','fixed')]+[(O/f'{m}-45.json',f'original-{m}-45.json') for m in ('noise30','fixed')]
    out=[]; summaries=[]
    for bank in ('adder-64-ripple','adder-64-prefix','multiplier-8'):
        for p,name in ps:
            z=replay(bank,p,T/f'{bank}--{name}');out.append(z);s=summarize(z);summaries.append(s);print(json.dumps(s),flush=True)
    iv=interval(ps[0][0]);
    with gzip.open(ROOT/'nodes.json.gz','wt') as f:json.dump(out,f,separators=(',',':'))
    summary=dict(summaries=summaries,one_asserted_zero_interval=iv,wall_s=time.monotonic()-st,git_commit=os.popen('git rev-parse HEAD').read().strip(),numpy_version=np.__version__,source_hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [Path(timing.__file__),Path(cert.__file__),Path(__file__)]})
    (ROOT/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
