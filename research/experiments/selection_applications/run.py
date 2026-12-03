import gzip
import json
import os
import sys
import time
from pathlib import Path
from itertools import permutations
for key in ('OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS'):os.environ[key]='1'
import numpy as np
from qiskit.synthesis import synth_cnot_count_full_pmh
from suite import build,encode,apply
import importlib.util
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('prior',HERE.parent/'selection_scale/run.py')
prior=importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
alpha=prior.alpha

def dynamic(x):
    m=x.copy();n=len(x);active=list(range(n));left=[];right=[]
    while len(active)>8:
        weight=m.sum(axis=1,dtype=int)
        cw=m.sum(axis=0,dtype=int)
        costs=weight+cw-2
        for j in np.where(np.diag(m)==0)[0]:
            q=int(np.flatnonzero(m[:,j])[0])
            costs[j]=int((m[q]^m[j]).sum())+int(cw[j])
        j=int(np.argmin(costs))
        if not m[j,j]:
            q=int(np.flatnonzero(m[:,j])[0]);left.append((active[q],active[j]));m[j]^=m[q]
        for i in np.flatnonzero(m[:,j]):
            if i!=j:
                left.append((active[j],active[i]));m[i]^=m[j]
        for i in np.flatnonzero(m[j]):
            if i!=j:
                right.append((active[i],active[j]));m[:,i]^=m[:,j]
        active.pop(j)
        m=np.delete(np.delete(m,j,0),j,1)
    return left,m,right[::-1],active

def pmh(x):
    circ=synth_cnot_count_full_pmh(x.astype(bool))
    return [tuple(circ.find_bit(z).index for z in op.qubits) for op in reversed(circ.data)]

def framebank(n):
    rng=np.random.default_rng(728039+n)
    choices=[(0,list(range(n)))]
    while len(choices)<50:
        f=int(rng.integers(4)),rng.permutation(n).tolist()
        if f not in choices:choices.append(f)
    return choices

def calculate(roots,mode,compiler,weights):
    rows=[]
    for root in roots:
        x=np.array(root['x'],np.uint8);n=len(x)
        prepared=[]
        start=time.perf_counter()
        choices=framebank(n)
        for k,p in choices:
            oriented=alpha.orient(x,k,p)
            if mode=='fixed':
                left,mid,right=prior.isolate(oriented)
                active=list(range(n-8,n))
            else:
                left,mid,right,active=dynamic(oriented)
            prepared.append((len(left)+len(right),left,mid,right,active,oriented))
        wrapper_seconds=time.perf_counter()-start
        chosen=sorted(range(50),key=lambda j:prepared[j][0])[:8]
        actions=list(permutations(range(8),2));tic=time.perf_counter()
        paths,status,calls,unique=alpha.greedy(weights,np.stack([v[2] for v in prepared]),actions)
        infer_seconds=time.perf_counter()-tic
        arms={}
        for gen in ['alpha','matched','pmh']:
            if mode=='dynamic' and gen=='pmh':continue
            candidates=[]
            start=time.perf_counter()
            for j,(cost,left,mid,right,active,ori) in enumerate(prepared):
                k,p=choices[j]
                if gen=='alpha' and status[j]!='solved':
                    candidates.append(dict(calls=len(paths[j]),status=status[j],outer=cost));continue
                if gen=='pmh':
                    seq=pmh(ori)
                else:
                    inner=[actions[a] for a in paths[j]] if gen=='alpha' else pmh(mid)
                    seq=left+[(active[a],active[b]) for a,b in inner]+right
                seq=[a*n+b for a,b in prior.back(seq,k,p)]
                prior.check(x,seq,n)
                candidates.append(dict(raw=seq,calls=len(paths[j]) if gen=='alpha' else 0,outer=cost))
            raw_seconds=time.perf_counter()-start
            valid=sorted([j for j in range(50) if 'raw' in candidates[j]],key=lambda j:len(candidates[j]['raw']))
            indices={'first8':[j for j in range(8) if j in valid],'screen8':[j for j in chosen if j in valid],'winner50':valid[:1],'top8of50':valid[:8]}
            for j in sorted(set(sum(indices.values(),[]))):
                v=candidates[j];start=time.perf_counter()
                seq=compiler.compile(v['raw'],n)
                assert apply(n,[divmod(a,n) for a in reversed(seq)])==encode(x)
                v.update(opt=seq,seconds=time.perf_counter()-start)
            scores={k:min((len(candidates[j]['opt']) for j in js),default=None) for k,js in indices.items()}
            arms[gen]=dict(candidates=candidates,ids=indices,scores=scores,raw_seconds=raw_seconds)
        refs=[]
        for r in root['references']:
            nr=r.copy()
            if 'forward' in r:
                seq=[c*n+t for c,t in reversed(r['forward'])]
                opt=compiler.compile(seq,n);prior.check(x,opt,n)
                nr['compiled']=opt
            refs.append(nr)
        rows.append(dict(name=root['name'],n=n,kind=root['kind'],x=root['x'],source=root.get('source'),refs=refs,arms=arms,
                         calls=calls,unique=unique,chosen=chosen,wrapper_seconds=wrapper_seconds,infer_seconds=infer_seconds))
    return rows

if __name__=='__main__':
    mode=sys.argv[1]
    big='--64' in sys.argv
    compiler=prior.Compiler()
    ck=alpha.base.R/'trained_models/Card_8/identity-mix/alphacnot_8ALL_id.pkl'
    w,_=alpha.base.read_checkpoint(ck,8)
    roots=build({64} if big else {16,24,32})
    if big: roots=roots[:3]
    rows=[]
    filename=HERE/(mode+('-64' if big else '')+'.json.gz')
    for root in roots:
        row=calculate([root],mode,compiler,w['pi'])[0]
        rows.append(row)
        if len(rows)%8==0 or len(rows)==len(roots):
            with gzip.GzipFile(filename,'wb',mtime=0,compresslevel=3) as stream:stream.write(json.dumps(rows,separators=(',',':')).encode())
        print(root['name'],root['n'],row['arms']['alpha']['scores'],flush=True)
    compiler.proc.stdin.close();assert compiler.proc.wait()==0
