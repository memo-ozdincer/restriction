"""Independent Clang backend and held-out timing for neural XOR circuits."""
import ctypes
import gzip
import hashlib
import json
import platform
import re
import statistics
import subprocess
import sys
import tempfile
from collections import Counter
from itertools import combinations
from pathlib import Path

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'selection_rework'))
from run import draft_panel
import numpy as np

U64=ctypes.POINTER(ctypes.c_uint64)
def pointer(a):
    return a.ctypes.data_as(U64)


def circuit_code(path):
    lines=[f'uint64_t v{i}=x[{i}];' for i in range(8)]
    for gate in reversed(path):
        a,b=divmod(gate,8)
        lines.append(f'v{b} ^= v{a};')
    return lines+[f'y[{i}]=v{i};' for i in range(8)]


def algebra_code(matrix, share):
    outputs=[set(np.flatnonzero(row).tolist()) for row in matrix]
    lines=[f'uint64_t v{i}=x[{i}];' for i in range(8)]
    index=8
    while share:
        counts=Counter(p for s in outputs for p in combinations(sorted(s),2))
        if not counts or max(counts.values())<2:
            break
        pair=min(counts,key=lambda p:(-counts[p],p))
        lines.append(f'uint64_t v{index}=v{pair[0]}^v{pair[1]};')
        for s in outputs:
            if set(pair)<=s:
                s.difference_update(pair)
                s.add(index)
        index+=1
    return lines+[f'y[{i}]='+'^'.join(f'v{k}' for k in sorted(s))+';' for i,s in enumerate(outputs)]


def run(directory):
    panel=draft_panel(589701)
    comp=subprocess.Popen(['/tmp/selection-rework-five','--retime-server'],stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE,text=True)
    assert comp.stdout.readline().strip()=='READY'
    function_src=['#include <stdint.h>']
    records=[]
    def emit(i,method,index,body,raw=None,path=None):
        name=f'circ{len(records)}'
        function_src.append(f'void {name}(const uint64_t *restrict x,uint64_t *restrict y){{'+''.join(body)+'}')
        records.append(dict(name=name,root=i,method=method,index=index,raw=raw,path=path))
    for i,(target,drafts) in enumerate(zip(panel['targets'],panel['drafts'])):
        emit(i,'direct',-1,algebra_code(target,False))
        emit(i,'cse',-1,algebra_code(target,True))
        for j,d in enumerate(drafts):
            if d['status']!='solved': continue
            raw=d['path']
            comp.stdin.write(' '.join(map(str,[8,0,len(raw),*raw]))+'\n');comp.stdin.flush()
            optimized=json.loads(comp.stdout.readline())['seq']
            emit(i,'raw',j,circuit_code(raw),len(raw),raw)
            emit(i,'optimized',j,circuit_code(optimized),len(raw),optimized)
    comp.stdin.close();assert comp.wait()==0
    src=directory/'code.c'; src.write_text('\n'.join(function_src))
    asm=directory/'code.s'
    subprocess.run(['clang','-O3','-S',str(src),'-o',str(asm)],check=True)
    assembly={}
    for line in asm.read_text().splitlines():
        label=re.match(r'^_(circ\d+):',line)
        if label:
            ins=assembly[label[1]]=[]
        elif line.startswith('\t') and re.match(r'^\t[a-z]',line):
            ins.append(line.split(';',1)[0].strip())
    assert len(assembly)==len(records)
    driver=directory/'timer.c'
    driver.write_text('''#include <stdint.h>
#include <time.h>
typedef void (*fun)(const uint64_t*,uint64_t*);
uint64_t measure(fun f, const uint64_t* a, uint64_t* b,int blocks,int rounds){
 struct timespec s,t; clock_gettime(CLOCK_MONOTONIC_RAW,&s);
 for(int r=0;r<rounds;r++) for(int k=0;k<blocks;k++) f(a+8*k,b+8*k);
 clock_gettime(CLOCK_MONOTONIC_RAW,&t);
 return (t.tv_sec-s.tv_sec)*1000000000ULL+t.tv_nsec-s.tv_nsec;
}''')
    libfile=directory/'program.dylib'
    subprocess.run(['clang','-O3','-dynamiclib',str(src),str(driver),'-o',str(libfile)],check=True)
    lib=ctypes.CDLL(str(libfile))
    lib.measure.argtypes=[ctypes.c_void_p,U64,U64,ctypes.c_int,ctypes.c_int]
    lib.measure.restype=ctypes.c_uint64
    truth=np.arange(256)[:,None]>>np.arange(8)&1
    def bit_planes(table):
        data=np.ascontiguousarray(np.packbits(table.T.astype('uint8'),axis=1,bitorder='little'))
        return np.ascontiguousarray(data.view('uint64').T)
    packed=bit_planes(truth)
    actual=np.zeros_like(packed)
    expected=[bit_planes((truth@np.array(m).T)&1) for m in panel['targets']]
    rng=np.random.default_rng(193157)
    a=rng.bit_generator.random_raw(32*8);b=np.zeros_like(a)
    funcs=[]
    for rec in records:
        ins=assembly[rec['name']]
        rec['assembly']=ins
        assert ins[-1]=='ret'
        f=getattr(lib,rec['name']);f.argtypes=[U64,U64];f.restype=None
        for k in range(4):
            f(pointer(packed[k]),pointer(actual[k]))
        assert np.array_equal(actual,expected[rec['root']])
        funcs.append(f)
    byroot=[[s for s,rec in enumerate(records) if rec['root']==i] for i in range(len(panel['targets']))]
    timing=np.empty((12,len(records)),dtype=int)
    pa,pb=pointer(a),pointer(b)
    for rep in range(len(timing)):
        for i in rng.permutation(len(byroot)):
            for k in rng.permutation(byroot[i]):
                timing[rep,k]=lib.measure(funcs[k],pa,pb,32,64)
    # Per round first/last halves are disjoint. Normalize to the same target's direct kernel.
    arms={}
    roots=[]
    for ids in byroot:
        native=[k for k in ids if records[k]['method']=='optimized']
        shortest=min(native,key=lambda k:records[k]['raw'])
        abstract=min(native,key=lambda k:len(records[k]['path']))
        picks=dict(direct=ids[0],cse=ids[1],shortest=shortest,abstract=abstract,
                   native=min(native,key=lambda k:(len(records[k]['assembly']),k)),
                   profiled=min(native,key=lambda k:np.median(timing[:6,k])))
        broad=ids
        picks['hybrid_profiled']=min(broad,key=lambda k:np.median(timing[:6,k]))
        picks['hybrid_static']=min(broad,key=lambda k:len(records[k]['assembly']))
        roots.append(picks)
        for arm,k in picks.items():
            data=arms.setdefault(arm,dict(size=[],ratio=[],nanoseconds=[]))
            data['size'].append(len(records[k]['assembly']))
            data['ratio'].append(float(np.median(timing[6:,k]/timing[6:,ids[0]])))
            data['nanoseconds'].append(float(np.median(timing[6:,k])/2048))
    for i,rec in enumerate(records):rec['batches_ns']=timing[:,i].tolist()
    raw=dict(seed=panel['seed'],calls=panel['calls'],targets=panel['targets'],records=records,picks=roots,
             clang=subprocess.check_output(['clang','--version'],text=True),source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),host=platform.machine())
    with gzip.open(here/'native.json.gz','wt') as out:json.dump(raw,out,separators=(',',':'))
    (here/'results.json').write_text(json.dumps(arms,separators=(',',':'))+'\n')
    print({k:(sum(v['size']),statistics.mean(v['ratio'])) for k,v in arms.items()})
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        run(Path(tmp))
