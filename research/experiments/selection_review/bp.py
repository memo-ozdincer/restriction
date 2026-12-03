"""Boyar–Matthews–Peralta XOR straight-line heuristic and two native controls."""
import ctypes
import gzip
import hashlib
import itertools
import json
import os
import platform
import random
import re
import subprocess
from pathlib import Path

import numpy as np

here=Path(__file__).resolve().parent
def read(name):
    for p in [here/name,here.parent/'selection_native'/name]:
        if p.exists():
            return json.load(gzip.open(p))
    raise FileNotFoundError(name)

def synth(target, seed):
    rng=random.Random(seed)
    forms=[1<<i for i in range(8)]
    available=set(forms)
    dist=np.array([v.bit_count() for v in range(256)],dtype=np.int16)
    indices=np.arange(256,dtype=int)
    targets=np.array(target,dtype=int)
    ops=[]
    while not set(target)<=available:
        pairs={}
        for i,j in itertools.combinations(range(len(forms)),2):
            val=forms[i]^forms[j]
            if val not in available:
                pairs.setdefault(val,[]).append((i,j))
        options=[v for v in target if v in pairs]
        if not options:
            vals=np.array(list(pairs),dtype=int)
            # Minimum subset size from available forms, minus one gives XOR distance.
            new=np.minimum(dist[targets],1+dist[targets[None,:]^vals[:,None]])-1
            total=new.sum(axis=1)
            minima=np.flatnonzero(total==total.min())
            norm=(new[minima]**2).sum(axis=1)
            options=vals[minima[norm==norm.max()]].tolist()
        val=options[0] if seed is None else rng.choice(options)
        a,b=pairs[val][0] if seed is None else rng.choice(pairs[val])
        ops.append((a,b))
        forms.append(val)
        available.add(val)
        dist=np.minimum(dist,1+dist[indices^val])
    return ops,[forms.index(v) for v in target]

def main():
    d=read('native.json.gz')
    arm=platform.machine()=='arm64'
    amd=None if arm else read('amd.json.gz')
    src=['#include <stdint.h>']
    paths=[]
    for i,m in enumerate(d['targets']):
        target=[sum(v<<j for j,v in enumerate(row)) for row in m]
        for j in range(8):
            ops,out=synth(target,None if j==0 else 73243+i*11+j)
            lines=[f'uint64_t v{z}=x[{z}];' for z in range(8)]
            lines+= [f'uint64_t v{k+8}=v{a}^v{b};' for k,(a,b) in enumerate(ops)]
            lines+= [f'y[{k}]=v{v};' for k,v in enumerate(out)]
            src.append(f'void bp{i*8+j}(const uint64_t *restrict x,uint64_t *restrict y){{'+''.join(lines)+'}')
            paths.append([ops,out])
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        p=Path(t);c=p/'bp.c';c.write_text('\n'.join(src))
        cc=['clang','-O3'] if arm else ['gcc','-O3','-march=native','-fPIC']
        subprocess.run(cc+['-c',str(c),'-o',str(p/'bp.o')],check=True)
        subprocess.run(cc+(['-dynamiclib'] if arm else ['-shared'])+[str(p/'bp.o'),'-o',str(p/'bp.so')],check=True)
        asm={}
        if arm:
            subprocess.run(cc+['-S',str(c),'-o',str(p/'bp.s')],check=True)
            for l in (p/'bp.s').read_text().splitlines():
                m=re.match(r'^_(bp\d+):',l)
                if m:
                    inst=asm[m[1]]=[]
                elif re.match(r'^\t[a-z]',l):
                    inst.append(l.strip().split(';')[0].strip())
            sizes={f:4*len(v) for f,v in asm.items()}
        else:
            symbols={}
            for l in subprocess.check_output(['nm','-S','--defined-only',str(p/'bp.o')],text=True).splitlines():
                s=l.split()
                if len(s)==4 and s[3].startswith('bp'):symbols[s[3]]=(int(s[0],16),int(s[1],16))
            sizes={k:v[1] for k,v in symbols.items()}
            active=None
            for l in subprocess.check_output(['objdump','-d','--no-show-raw-insn',str(p/'bp.o')],text=True).splitlines():
                m=re.search(r'<(bp\d+)>:$',l)
                if m:
                    active=m[1];asm[active]=[];continue
                m=re.match(r'\s*([0-9a-f]+):\s+(\S.*)$',l)
                if m and active:
                    a,s=symbols[active]
                    if a<=int(m[1],16)<a+s:asm[active].append(m[2])
        lib=ctypes.CDLL(str(p/'bp.so'))
        ptr=ctypes.POINTER(ctypes.c_uint64)
        bits=(np.arange(256)[:,None]>>np.arange(8))&1
        def planes(x):
            return np.ascontiguousarray(np.ascontiguousarray(np.packbits(x.T.astype('uint8'),axis=1,bitorder='little')).view('uint64').T)
        truth=planes(bits)
        results=[]
        for i,matrix in enumerate(d['targets']):
            want=planes((bits@np.array(matrix).T)&1)
            opts=[]
            for j in range(8):
                name=f'bp{8*i+j}'
                fn=getattr(lib,name);fn.argtypes=[ptr,ptr];fn.restype=None
                got=np.zeros_like(want)
                for block in range(4):
                    fn(truth[block].ctypes.data_as(ptr),got[block].ctypes.data_as(ptr))
                assert np.array_equal(got,want)
                opts.append([sizes[name],len(asm[name])])
            def native(k):
                r=d['records'][k]
                return [len(r['assembly'])*4,len(r['assembly'])] if arm else [amd['sizes'][r['name']][1],len(amd['assembly'][r['name']])]
            indices=[k for k,r in enumerate(d['records']) if r['root']==i]
            neural=[k for k in indices if d['records'][k]['method']=='optimized']
            methods={'bp':opts,'bp1':opts[:1],'cse':[native(d['picks'][i]['cse'])],
                     'neural':[native(k) for k in neural], 'hybrid':[native(k) for k in indices]}
            results.append({method:[min(x[z] for x in pool) for z in range(2)] for method,pool in methods.items()})
        out={'source_sha256':hashlib.sha256(c.read_bytes()).hexdigest(),'compiler':subprocess.check_output(cc[:1]+['--version'],text=True).splitlines()[0],
             'rows':results,'assembly':asm,'paths':paths}
        with gzip.open(here/('bp-arm.json.gz' if arm else 'bp-amd.json.gz'),'wt') as f:json.dump(out,f,separators=(',',':'))
        for label in results[0]:print(label,np.mean([x[label] for x in results],axis=0))
        for label in ['neural','hybrid']:
            diff=np.array([np.array(x[label])-x['bp'] for x in results])
            print(label,'strict smaller than BP bytes/ins',(diff<0).sum(axis=0), 'portfolio saves', np.minimum(0,diff).sum(axis=0))
if __name__=='__main__':main()
