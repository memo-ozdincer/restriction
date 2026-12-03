"""Run the same C functions on a physical x86-64 host. Requires GCC and binutils."""
import ctypes
import gzip
import hashlib
import json
import os
import platform
import re
import subprocess
import time
from pathlib import Path
import numpy as np

base=Path(__file__).parent
d=json.load(gzip.open(base/'native.json.gz'))
records=d['records']
# Compile the exact C source whose digest was recorded by the ARM run.
src=base/'code.c'
assert hashlib.sha256(src.read_bytes()).hexdigest()==d['source_sha256']
command=['gcc','-O3','-march=native','-fPIC']
subprocess.run(command+['-c','code.c','-o','code.o'],check=True)
subprocess.run(command+['-shared','code.o','timer.c','-o','amd.so'],check=True)
sizes={}
for line in subprocess.check_output(['nm','-S','--defined-only','code.o'],text=True).splitlines():
    fields=line.split()
    if len(fields)==4 and fields[3].startswith('circ'):
        sizes[fields[3]]=(int(fields[0],16),int(fields[1],16))
assembly={}
active=None
for line in subprocess.check_output(['objdump','-d','--no-show-raw-insn','code.o'],text=True).splitlines():
    m=re.search(r'<(circ\d+)>:$',line)
    if m:
        active=m[1];assembly[active]=[]
        continue
    m=re.match(r'\s*([0-9a-f]+):\s+(\S.*)$',line)
    if m and active:
        a,size=sizes[active]
        if a<=int(m[1],16)<a+size:assembly[active].append(m[2])
assert len(assembly)==len(records)
u=ctypes.POINTER(ctypes.c_uint64)
ptr=lambda a:a.ctypes.data_as(u)
lib=ctypes.CDLL(str(base.resolve()/'amd.so'))
lib.measure.argtypes=[ctypes.c_void_p,u,u,ctypes.c_int,ctypes.c_int]
lib.measure.restype=ctypes.c_uint64
def planes(x):
    return np.ascontiguousarray(np.ascontiguousarray(np.packbits(x.T.astype('uint8'),axis=1,bitorder='little')).view('uint64').T)
truth=np.arange(256)[:,None]>>np.arange(8)&1
bits=planes(truth)
out=np.zeros_like(bits)
expected=[planes((truth@np.asarray(m).T)&1) for m in d['targets']]
funcs=[]
for rec in records:
    f=getattr(lib,rec['name']); f.argtypes=[u,u];f.restype=None
    for i in range(4):f(ptr(bits[i]),ptr(out[i]))
    assert np.array_equal(out,expected[rec['root']]);funcs.append(f)
pin=min(os.sched_getaffinity(0));os.sched_setaffinity(0,{pin})
rng=np.random.default_rng(193157)
a=rng.bit_generator.random_raw(32*8);b=np.zeros_like(a)
pa,pb=ptr(a),ptr(b)
timing=np.empty((12,len(records)),dtype=int)
rows=[[k for k,r in enumerate(records) if r['root']==i] for i in range(len(d['targets']))]
for rep in range(len(timing)):
    for i in rng.permutation(len(rows)):
        for k in rng.permutation(rows[i]):
            timing[rep,k]=lib.measure(funcs[k],pa,pb,32,64)
stat={}
chosen=[]
for i,ids in enumerate(rows):
    candidates=[k for k in ids if records[k]['method']=='optimized']
    def nbytes(k):return sizes[records[k]['name']][1]
    def ninst(k):return len(assembly[records[k]['name']])
    def speed(k):return np.median(timing[:6,k])
    picks={k:d['picks'][i][k] for k in ['abstract','shortest','direct','cse']}
    picks.update(arm_native=d['picks'][i]['native'],amd_inst=min(candidates,key=ninst),
                 amd_bytes=min(candidates,key=nbytes),amd_profile=min(candidates,key=speed),
                 hybrid_inst=min(ids,key=ninst),hybrid_bytes=min(ids,key=nbytes),
                 hybrid_profile=min(ids,key=speed))
    chosen.append(picks)
    for method,k in picks.items():
        stat.setdefault(method,[]).append(dict(bytes=nbytes(k),ins=ninst(k),ratio=float(np.median(timing[6:,k]/timing[6:,ids[0]])),ns=float(np.median(timing[6:,k])/2048)))
result=dict(source=d['source_sha256'],gcc=subprocess.check_output(['gcc','--version'],text=True).splitlines()[0],
            cpu=subprocess.check_output(['lscpu'],text=True),host=platform.node(),affinity=pin,sizes=sizes,
            assembly=assembly,timing=timing.tolist(),chosen=chosen,arms=stat)
with gzip.open(base/'amd.json.gz','wt') as f:json.dump(result,f,separators=(',',':'))
print({k:[sum(x['ins'] for x in v),sum(x['bytes'] for x in v),round(np.mean([x['ratio'] for x in v]),4)] for k,v in stat.items()})
