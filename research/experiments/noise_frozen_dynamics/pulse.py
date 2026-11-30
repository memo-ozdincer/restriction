import sys,json
from pathlib import Path
import numpy as np
from audit import root,run,T
src=root.parent/'internal_computation_panel/results/internal_compute_puzzle/results'
src2=root.parent/'internal_computation_followup/results/internal_snapshot_exposure/results'
banks={'long':run.bank(104391,64,2,4,6),'deep':run.bank(104392,64,3,3,4)}
def measure(P,boards):
    nb,mask,x=run.pack(boards); B=len(boards); r=np.arange(B); C=len(P['out']); p=np.array([b.root for b in boards]); goals=np.array([b.target for b in boards]);valid=x[:,:,0,None]
    x[r,p,2]=1; xx=x.copy();xx[:,:,1]=0
    cand=np.array([[a[0] for a in b.options[b.root]] for b in boards]); true=np.array([run.true_next(b,b.root) for b in boards])
    h=np.zeros((B,x.shape[1],C),'f');a=h.copy();null=h.copy();ns=[h.copy() for _ in range(8)]
    bx=x@P['obs']+P['bias'];ba=xx@P['obs']+P['bias'];rng=np.random.default_rng(881282)
    def step(h,b):return np.tanh(h@P['self']+run.gather(h,nb,mask)@P['near']+b)*valid
    def margins(h):
        l=h[r[:,None],cand]@P['out'];return l[r,true]-l[r,1-true]
    values=[]
    for t in range(1,T+1):
        h=step(h,bx);a=step(a,ba);null=step(null,ba);ns=[step(n,ba) for n in ns]
        if t==6:
            delta=h[r,goals]-null[r,goals];a[r,goals]+=delta
            for n in ns:
                v=rng.normal(size=(B,C)).astype('f');v/=np.linalg.norm(v,axis=1,keepdims=True);n[r,goals]+=v*np.linalg.norm(delta,axis=1,keepdims=True)
        m0=margins(null);ms=margins(a)
        values.append({'t':t,'true_margin':float(np.mean(margins(h)-m0)),
          'pulse_margin':float(np.mean(ms-m0)),'pulse_abs_margin':float(np.abs(ms-m0).mean()),
          'random_abs_margin':float(np.mean([np.mean(np.abs(margins(n)-m0)) for n in ns])),
          'random_signed_margin':float(np.mean([np.mean(margins(n)-m0) for n in ns])),
          'pulse_l2':float(np.linalg.norm(a-null)/np.sqrt(valid.sum()*C)),
          'random_l2':float(np.mean([np.linalg.norm(n-null)/np.sqrt(valid.sum()*C) for n in ns]))})
    return values
out={}
for file in [src/f'fixed-{s}.json' for s in range(42,46)]+[src/f'hidden_noise-{s}.json' for s in range(42,46)]+[src/'variable-42.json',src2/'same-42.json']:
    P={k:np.array(v,'f') for k,v in json.loads(file.read_text())['weights'].items()}
    out[file.stem]={}
    for name,bank in banks.items():
        out[file.stem][name]=measure(P,bank)
    print(file.stem, [out[file.stem]['long'][i-1] for i in (18,64,128)],flush=True)
(root/'pulse.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
