"""Frozen finite-time tangent growth diagnostic."""
from pathlib import Path
import json, numpy as np
from probe import base,POLICIES,HERE
def exponent(P,bank):
    nb,mask,x=base.pack(bank); rows=np.arange(len(bank));pos=np.array([b.root for b in bank]);x[rows,pos,2]=1
    valid=x[:,:,0,None]; h=np.zeros((*x.shape[:2],len(P['out'])),'f');b=x@P['obs']+P['bias']
    def f(h):return np.tanh(h@P['self']+base.gather(h,nb,mask)@P['near']+b)*valid
    rng=np.random.default_rng(111)
    for _ in range(128):h=f(h)
    v=rng.normal(size=h.shape).astype('f')*valid
    def norm(a): return np.sqrt((a.astype('d')**2).sum((1,2),keepdims=True)).clip(1e-30)
    v=v/norm(v).astype('f')
    j=(1-f(h)**2)*valid*(v@P['self']+base.gather(v,nb,mask)@P['near'])
    fd=(f(h+0.01*v)-f(h-0.01*v))/0.02
    err=norm(fd-j)/norm(j)
    assert np.median(err)<.01
    logs=[]
    for _ in range(256):
        h=f(h);v=(1-h*h)*valid*(v@P['self']+base.gather(v,nb,mask)@P['near'])
        n=norm(v);logs.append(np.log(n[:,0,0]));v=v/n.astype('f')
    a=np.stack(logs)[64:].mean(0)
    return {'per_board':a.tolist(),'median':float(np.median(a)),'positive_fraction':float((a>0).mean()),'median_relative_jvp_error':float(np.median(err))}
def main():
    out={}
    for f in sorted(POLICIES.glob('*-4[2-5].json')):
        d=json.loads(f.read_bytes());P={k:np.array(v,'f') for k,v in d['weights'].items()}
        out[f.stem]={}
        for s in [99011,99012]:
            rng=np.random.default_rng(s);bank=[base.make_board(rng,2,4,6) for _ in range(64)]
            out[f.stem][str(s)]=exponent(P,bank)
        print(f.stem,out[f.stem]['99011']['median'],out[f.stem]['99011']['positive_fraction'],flush=True)
    (HERE/'tangent_results.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
