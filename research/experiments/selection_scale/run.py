"""Compare raw and compiled selection on actual CNOTRL target matrices."""
import gzip
import hashlib
import importlib.util
import itertools
import json
import os
import subprocess
import sys
import time
from pathlib import Path

for key in ('OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS'):
    os.environ[key]='1'

import numpy as np
from qiskit.synthesis import synth_cnot_count_full_pmh
import qiskit

HERE=Path(__file__).resolve().parent
BASE=HERE.parent/'alphacnot_deep_20261203/larger'
spec=importlib.util.spec_from_file_location('frozen_cnot',BASE/'run.py')
alpha=importlib.util.module_from_spec(spec)
spec.loader.exec_module(alpha)
DATA=Path(os.environ.get('CNOTRL_ROOT','/tmp/cnotrl-research'))
NAMES=['Rare','Medium','Overcooked']

def isolate(x):
    m=x.copy()
    left,right=[],[]
    for k in range(len(m)-8):
        def row(c,t):
            m[t]^=m[c]
            left.append((c,t))
        if m[k,k]==0:
            row(k+int(np.flatnonzero(m[k:,k])[0]), k)
        for i in np.flatnonzero(m[k+1:,k])+k+1:
            row(k,int(i))
        for i in np.flatnonzero(m[k,k+1:])+k+1:
            m[:,i]^=m[:,k]
            right.append((int(i),k))
    q=len(m)-8
    assert np.array_equal(m[:q,:q],np.eye(q)) and not m[q:,:q].any() and not m[:q,q:].any()
    return left,m[q:,q:].copy(),right[::-1]

def back(seq,k,p):
    q=np.argsort(p)
    gates=[(int(q[c]),int(q[t])) for c,t in seq]
    if k in (1,2):
        gates.reverse()
    return [(t,c) for c,t in gates] if k in (2,3) else gates

def check(x,seq,n):
    rows=[sum(int(bit)<<j for j,bit in enumerate(row)) for row in x]
    for a in seq:
        c,t=divmod(a,n)
        assert 0<=c<n and 0<=t<n and c!=t
        rows[t]^=rows[c]
    assert rows==[1<<i for i in range(n)]

class Compiler:
    def __init__(self):
        exe='/tmp/rrl-selection-scale-compiler'
        subprocess.run(['c++','-std=c++17','-O3','-DLOCAL_WIDTH=5',str(HERE.parent/'consequence_circuit/windows.cpp'),'-o',exe],check=True)
        self.proc=subprocess.Popen([exe,'--retime-server'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        assert self.proc.stdout.readline().strip()=='READY'

    def chunk(self,gates,n):
        wires=sorted({x for a in gates for x in divmod(a,n)})
        if len(wires)<2:
            return []
        code=[8*wires.index(a//n)+wires.index(a%n) for a in gates]
        self.proc.stdin.write(' '.join(map(str,[8,1,len(code),*code]))+'\n')
        self.proc.stdin.flush()
        ans=json.loads(self.proc.stdout.readline())['seq']
        if any(a//8>=len(wires) or a%8>=len(wires) for a in ans):
            # The local optimum could in principle use an unseen spare clean wire.
            # Passing the original segment preserves the larger circuit's behavior.
            return gates
        return [n*wires[a//8]+wires[a%8] for a in ans]

    def sweep(self,seq,n):
        out,chunk,used=[],[],set()
        for a in seq:
            new=set(divmod(a,n))
            if len(used|new)>8:
                out.extend(self.chunk(chunk,n))
                chunk,used=[],set()
            chunk.append(a)
            used|=new
        out.extend(self.chunk(chunk,n))
        return out

    def compile(self,seq,n):
        while True:
            start=len(seq)
            seq=self.sweep(seq,n)
            seq=self.sweep(seq[::-1],n)[::-1]
            if len(seq)==start:
                return seq

def resolve(rows,x,n,compiler):
    valid=[j for j,r in enumerate(rows) if r.get('seq') is not None]
    assert valid
    indexes={}
    start=time.perf_counter()
    for k in (8,50):
        sol=[j for j in valid if j<k]
        if not sol: continue
        min_pre=min(len(rows[j]['seq']) for j in sol)
        ties=[j for j in sol if len(rows[j]['seq'])==min_pre]
        need=sol if k==8 else ties[:1]
        for j in need:
            if 'opt' in rows[j]:
                continue
            t=time.perf_counter()
            new=compiler.compile(rows[j]['seq'],n)
            rows[j]['seconds_compile']=time.perf_counter()-t
            check(x,new,n)
            rows[j]['opt']=new
        indexes[f'winner{k}']=ties[0]
        if k==8:
            indexes['ties8']=min(ties,key=lambda j:len(rows[j]['opt']))
            indexes['all8']=min(sol,key=lambda j:len(rows[j]['opt']))
    return indexes,time.perf_counter()-start

def main():
    t=time.perf_counter()
    compiler=Compiler()
    ck=alpha.base.R/'trained_models/Card_8/identity-mix/alphacnot_8ALL_id.pkl'
    w,_=alpha.base.read_checkpoint(ck,8)
    A=list(itertools.permutations(range(8),2))
    metadata=dict(base=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
                  qiskit=qiskit.__version__,source=subprocess.check_output(['git','-C',str(DATA),'rev-parse','HEAD'],text=True).strip(),
                  weights=hashlib.sha256(ck.read_bytes()).hexdigest(),setup_seconds=time.perf_counter()-t)
    result=[]
    for n in (9,12,15):
        rng=np.random.default_rng(728039+n)
        frames=[(0,list(range(n)))]
        while len(frames)<50:
            pair=(int(rng.integers(4)),rng.permutation(n).tolist())
            if pair not in frames:frames.append(pair)
        ids=[(group,i) for group in NAMES for i in range(12)]
        roots=[]
        tasks=[]
        for group,i in ids:
            path=DATA/f'data/Input/{n}/{group}/test_{i}.txt'
            x=np.loadtxt(path,dtype=np.uint8)
            assert x.shape==(n,n)
            roots.append(dict(name=group,id=i,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),matrix=x.tolist()))
            for k,p in frames:
                ori=alpha.orient(x,k,p)
                left,mid,right=isolate(ori)
                tasks.append((ori,left,mid,right))
        tic=time.perf_counter()
        seq,status,calls,unique=alpha.greedy(w['pi'],np.stack([v[2] for v in tasks]),A)
        inference=time.perf_counter()-tic
        for i,root in enumerate(roots):
            x=np.array(root['matrix'],np.uint8)
            model=[]
            classic=[]
            for j,(k,p) in enumerate(frames):
                idx=i*50+j
                ori,left,mid,right=tasks[idx]
                neural=dict(status=status[idx],calls=len(seq[idx]),outer=len(left)+len(right))
                if status[idx]=='solved':
                    local=[(A[a][0]+n-8,A[a][1]+n-8) for a in seq[idx]]
                    circuit=back(left+local+right,k,p)
                    neural['seq']=[n*c+t for c,t in circuit]
                    check(x,neural['seq'],n)
                model.append(neural)
                tic=time.perf_counter()
                qc=synth_cnot_count_full_pmh(ori.astype(bool))
                assert all(op.operation.name=='cx' for op in qc.data)
                pmh=[tuple(qc.find_bit(z).index for z in op.qubits) for op in qc.data]
                path=[n*c+t for c,t in back(pmh[::-1],k,p)]
                elapsed=time.perf_counter()-tic
                check(x,path,n)
                classic.append(dict(seq=path,seconds=elapsed))
            for name,rows in [('learned',model),('pmh',classic)]:
                picks,secs=resolve(rows,x,n,compiler)
                root[name]=dict(rows=rows,indexes=picks,postprocess_seconds=secs)
        result.append(dict(n=n,frames=frames,roots=roots,calls=calls,unique=unique,inference_seconds=inference))
        print('width',n,[(a,sum(len(r[a]['rows'][r[a]['indexes']['all8']]['opt']) for r in roots)) for a in ['learned','pmh']],flush=True)
        with gzip.GzipFile(HERE/'routes.json.gz','wb',mtime=0) as f:
            f.write(json.dumps(dict(metadata=metadata,result=result),separators=(',',':')).encode())
    compiler.proc.stdin.close()
    assert compiler.proc.wait()==0

if __name__=='__main__':
    main()
