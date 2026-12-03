from pathlib import Path
import ctypes as c
import gzip
import json
import os
import platform
import subprocess
import numpy as np

base=Path(__file__).resolve().parent
inputs=json.loads((base/'inputs.json').read_text())
pin=min(os.sched_getaffinity(0))
os.sched_setaffinity(0,{pin})
lib=c.CDLL(str(base/'kernels.so'))
ptr=c.POINTER(c.c_uint64)
def addr(x):return x.ctypes.data_as(ptr)
def planes(x):
    return np.ascontiguousarray(np.ascontiguousarray(np.packbits(x.T.astype('uint8'),axis=1,bitorder='little')).view('uint64').T)
def func(name):
    f=getattr(lib,name);f.argtypes=[ptr,ptr,c.c_size_t,c.c_uint64];f.restype=None
    return f
affine=func('affine')
lib.timer.argtypes=[c.c_void_p,ptr,ptr,c.c_size_t,c.c_uint64,c.c_int];lib.timer.restype=c.c_uint64
truth=(np.arange(256)[:,None]>>np.arange(8))&1
packed=planes(truth)
def mask(m):return sum(int(x)<<(8*i+j) for i,row in enumerate(m) for j,x in enumerate(row))
rng=np.random.default_rng(820193)
random_bits=rng.bit_generator.random_raw((11,8))
cases=list(inputs['cases'])
roots=[[j for j,r in enumerate(cases) if r['root']==i] for i in range(100)]
funcs=[func(v['name']) for v in cases]+[affine]
masks=[mask(m) for m in inputs['targets']]
for i,m in enumerate(inputs['targets']):
    expected=planes((truth@np.array(m).T)&1)
    large=np.zeros_like(random_bits)
    for w,rr in enumerate(m):
        for bit,v in enumerate(rr):
            if v:large[:,w]^=random_bits[:,bit]
    for j in (roots[i] if i<100 else [])+[len(cases)]:
        for x,want in [(packed,expected),(random_bits,large),(packed[:1],expected[:1])]:
            out=np.zeros_like(x);funcs[j](addr(x),addr(out),len(x),masks[i])
            assert np.array_equal(want,out),(i,j)
results={}
for blocks in (1,32,4096):
    x=rng.bit_generator.random_raw((blocks,8));y=np.zeros_like(x);a,b=addr(x),addr(y)
    rounds=max(1,4096//blocks); measurements=[]
    for rep in range(12):
        table=[None]*100
        for i in rng.permutation(100):
            options=roots[i]+[len(cases)]
            t=np.zeros(len(options),dtype=np.int64)
            for j in rng.permutation(len(options)):
                t[j]=lib.timer(funcs[options[j]],a,b,blocks,masks[i],rounds)
            table[i]=t.tolist()
        measurements.append(table)
    rows=[]
    for i,ids in enumerate(roots):
        ar=np.array([s[i] for s in measurements])
        profile=np.median(ar[:6],axis=0)
        selected={family:min((k for k,id_ in enumerate(ids) if cases[id_]['method']==family),key=lambda k:profile[k]) for family in ('bp','neural')}
        selected['affine']=len(ids)
        test={k:float(np.median(ar[6:,j])/blocks/rounds) for k,j in selected.items()}
        rows.append(dict(ids=ids,selected=selected,test_ns=test,batches=ar.tolist()))
    results[str(blocks)]=rows
    print(blocks,{g:np.mean([r['test_ns'][g] for r in rows]) for g in ('affine','bp','neural')},flush=True)
with gzip.open(base/'results.json.gz','wt') as f:
    json.dump(dict(cpu=subprocess.check_output(['lscpu'],text=True),gcc=subprocess.check_output(['gcc','--version'],text=True),
                   node=platform.node(),pinned=pin,cases=cases,results=results,verified_matrices=len(masks)),f,separators=(',',':'))
