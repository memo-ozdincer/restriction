from pathlib import Path
import json,gzip,os,ctypes as c,platform
import numpy as np
base=Path(__file__).resolve().parent;lib=c.CDLL(str(base/'wide.so'))
d=json.loads((base/'wide.json').read_text());cases=d['cases']
P=c.POINTER(c.c_uint64);ptr=lambda a:a.ctypes.data_as(P)
clock=lib.wide_timer;clock.argtypes=[c.c_void_p,P,P,c.c_size_t,P,c.c_int];clock.restype=c.c_uint64
pin=min(os.sched_getaffinity(0));os.sched_setaffinity(0,{pin})
rng=np.random.default_rng(487193)
rows=[]
for i,r in enumerate(d['roots']):
    n=r['n'];mask=np.array(r['tiles'],dtype='uint64');mat=np.array(r['matrix'])
    target=[k for k,v in enumerate(cases) if v['root']==i]
    basis=np.eye(n,dtype='uint64')*np.iinfo('uint64').max
    x=np.concatenate((basis,rng.bit_generator.random_raw((9,n))))
    want=np.zeros_like(x)
    for t,rr in enumerate(mat):
        for a in np.flatnonzero(rr):want[:,t]^=x[:,a]
    funcs=[]
    for k in target:
        f=getattr(lib,cases[k]['name']);f.argtypes=[P,P,c.c_size_t,P];f.restype=None
        obtained=np.zeros_like(x);f(ptr(x),ptr(obtained),len(x),ptr(mask))
        assert np.array_equal(obtained,want),(r['name'],k);funcs.append(f)
    timings={}
    for blocks in (32,4096):
        x=rng.bit_generator.random_raw((blocks,n));y=np.zeros_like(x)
        a,b,m=ptr(x),ptr(y),ptr(mask)
        rounds=max(1,4096//blocks);ts=np.zeros((12,len(funcs)),dtype=int)
        for t in range(12):
            for j in rng.permutation(len(funcs)):ts[t,j]=clock(funcs[j],a,b,blocks,m,rounds)
        med=np.median(ts[:6],axis=0)
        selected={method:min([j for j,k in enumerate(target) if cases[k]['method']==method],key=lambda j:med[j])
                  for method in sorted({cases[k]['method'] for k in target})}
        timings[str(blocks)]=dict(selected=selected,ns={k:float(np.median(ts[6:,j])/rounds/blocks) for k,j in selected.items()},samples=ts.tolist())
    rows.append(dict(name=r['name'],n=n,kind=r['kind'],ids=target,time=timings))
with gzip.open(base/'wide_results.json.gz','wt') as f:json.dump(dict(node=platform.node(),cases=cases,rows=rows),f,separators=(',',':'))
for kind in ('published','analytic'):
    rs=[r for r in rows if r['kind']==kind]
    print(kind,len(rs),[(k,np.mean([r['time']['32']['ns'][k] for r in rs if k in r['time']['32']['ns']])) for k in ('alpha','supplied','cse','affine_fixed','affine_generic')])
