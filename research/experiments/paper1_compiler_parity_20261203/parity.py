"""Locked parity, compare CNOT-only public synthesis in common frames."""
import os
for var in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS'):os.environ[var]='1'
import argparse, gzip, json, time, math, subprocess, sys, pathlib, traceback, importlib.metadata
from pathlib import Path
T0=time.monotonic()
import numpy as np
H=Path(__file__).resolve().parent; E=H.parent

def read(path):return json.load(gzip.open(path,'rt') if path.suffix=='.gz' else path.open())
def panels():
    locked=read(E/'consequence_circuit/confirm.json')
    frames=read(E/'alphacnot_deep_20261203/larger/8-summary.json')['coords'][1:]
    yield 'GL8_locked',8,[dict(id=i,matrix=x) for i,x in enumerate(locked['gold'])],frames
    screen=read(E/'selection_scale/screen.json.gz')
    bank=read(E/'selection_scale/routes.json.gz')['result']
    for s,b in zip(screen,bank):
        n=s['n'];assert n==b['n']
        yield f'CNOTRL{n}',n,s['roots'],b['frames']

def inv(x):
    a=x.copy();r=np.eye(len(a),dtype=np.uint8)
    for j in range(len(a)):
        p=j+int(np.flatnonzero(a[j:,j])[0]);a[[p,j]]=a[[j,p]];r[[p,j]]=r[[j,p]]
        for i in range(len(a)):
            if i!=j and a[i,j]:a[i]^=a[j];r[i]^=r[j]
    assert np.array_equal(a,np.eye(len(a),dtype=np.uint8))
    return r

def orient(x,k,p):
    z=x if k==0 else inv(x) if k==1 else x.T if k==2 else inv(x).T
    q=np.argsort(p)
    return z[np.ix_(q,q)]

def unframe(ops,k,p,n):
    q=np.argsort(p)
    a=[(int(q[i]),int(q[j])) for i,j in ops]
    if k in (1,2):a.reverse()
    if k in (2,3):a=[(j,i) for i,j in a]
    return [n*c+t for c,t in a]

def verify(x,seq):
    n=len(x); rows=[sum(int(bit)<<j for j,bit in enumerate(row)) for row in x]
    for a in seq:
        c,t=divmod(a,n);assert 0<=c<n and 0<=t<n and c!=t;rows[t]^=rows[c]
    assert rows==[1<<i for i in range(n)], (x.tolist(),seq)

def qiskit_ops(circ):
    ops=[]
    for inst in circ.data:
        qs=[circ.find_bit(q).index for q in inst.qubits]
        if inst.operation.name=='cx':assert len(qs)==2;ops.append(tuple(qs))
        elif inst.operation.name=='swap':
            a,b=qs;ops += [(a,b),(b,a),(a,b)]
        elif inst.operation.name=='barrier':continue
        else:raise ValueError('non-CNOT operation '+inst.operation.name)
    return ops[::-1]

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--method',choices=['qiskit','pyzx','clifford_greedy','clifford_brug','qiskit_default','pyzx_default'],required=True); ap.add_argument('--frames',type=int,default=50);a=ap.parse_args()
    if a.method.startswith('qiskit'):
        import qiskit
        from qiskit.synthesis import synth_cnot_count_full_pmh
        def candidates(z,strong):
            ss=[None,*range(1,len(z)+1)] if strong and a.method=='qiskit' else [None]
            return [(str(s),qiskit_ops(synth_cnot_count_full_pmh(z.astype(bool),section_size=s))) for s in ss]
    elif a.method.startswith('pyzx'):
        from pyzx.linalg import Mat2
        def candidates(z,strong):
            opt=strong and a.method=='pyzx'
            return [(('optimized' if opt else 'default'),[(g.target,g.control) for g in Mat2(z.tolist()).to_cnots(optimize=opt)])]
    else:
        import cliffordopt as cl, qiskit
        def candidates(z,strong):
            p=cl.paramObj();p.mode='GL';p.minDepth=False;p.entanglingGate='CX';p.method=('greedy' if a.method=='clifford_greedy' else 'CNOT_brug')
            p.hv=1;p.hi=1;p.ht=1;p.hl=1;p.hr=3;p.qMax=10000; p.wMax=1000 # published greedy vector defaults; bounded failure guard
            # synth_GL consumes *row vector* convention; convert standard column-vector map into transpose.
            q=cl.synth_GL(z.T.astype(np.int64),p)
            if not q[4]:raise ValueError('CliffordOpt native verification failed')
            return [(p.method,qiskit_ops(qiskit.QuantumCircuit.from_qasm_str(q[6])))]
    load=time.monotonic()-T0
    versions={m:importlib.metadata.version(m) for m in ('numpy','qiskit','pyzx','cliffordopt') if any(d.metadata['Name'].lower()==m for d in importlib.metadata.distributions())}
    # Sanity is independent of locked panels. Asymmetric known circuit avoids convention ambiguity.
    smoke=np.eye(3,dtype=np.uint8);smoke[1]^=smoke[0];smoke[2]^=smoke[1]
    start=time.monotonic()
    for _,seq in candidates(smoke,False):verify(smoke,[3*c+t for c,t in seq])
    startup=time.monotonic()-start
    out=dict(method=a.method,versions=versions,import_seconds=load,warmup_seconds=startup,panels=[])
    for name,n,roots,frames in panels():
        rows=[];tpanel=time.monotonic()
        for i,r in enumerate(roots):
            x=np.array(r['matrix'],np.uint8);row=dict(root=r,default=None,frames=[])
            for j,(k,p,strong) in enumerate([(0,list(range(n)),False),*((k,p,True) for k,p in frames[:a.frames])]):
                t=time.monotonic();z=orient(x,k,p)
                try:
                    cs=candidates(z,strong)
                    pool=[]
                    for label,ops in cs:
                        seq=unframe(ops,k,p,n);verify(x,seq);pool.append(dict(config=label,seq=seq))
                    item=dict(best=min(pool,key=lambda it:len(it['seq'])),lengths=[len(it['seq']) for it in pool],configs=len(pool),seconds=time.monotonic()-t)
                    if a.method=='pyzx' and strong:item['actual_internal_attempts']=n
                except Exception as ex:
                    item=dict(error=repr(ex),seconds=time.monotonic()-t)
                if j==0:row['default']=item
                else:row['frames'].append(item)
            rows.append(row)
            if (i+1)%12==0:print(a.method,name,i+1,'/',len(roots),round(time.monotonic()-tpanel,2),flush=True)
        out['panels'].append(dict(name=name,n=n,rows=rows,frames=frames[:a.frames],wall=time.monotonic()-tpanel))
        with gzip.GzipFile(H/f'{a.method}.json.gz','wb',mtime=0) as f:f.write(json.dumps(out,separators=(',',':')).encode())
if __name__=='__main__':main()
