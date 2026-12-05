import sys,time,json,gzip,itertools as it,hashlib,math,os
from pathlib import Path
import numpy as np
import qiskit
from qiskit import QuantumCircuit,transpile
from qiskit.transpiler import CouplingMap
from qiskit.synthesis import synth_cnot_count_full_pmh
P=Path(__file__).parent;E=P.parent
A=E/'paper1_postcompile_prune_20261203/archive.json.gz'
D=E/'selection_applications/dynamic.json.gz';D64=E/'selection_applications/dynamic-64.json.gz'
def bits(x):return [sum(int(v)<<j for j,v in enumerate(row)) for row in x]
def verify(x,seq,n):
 y=bits(x)
 for k in seq:
  a,b=divmod(k,n);assert a!=b;y[b]^=y[a]
 return y==[1<<i for i in range(n)]
def topology(n,kind):
 if kind=='line':return CouplingMap.from_line(n),list(range(n))
 h=max(i for i in range(1,math.isqrt(n)+1) if n%i==0);w=n//h
 return CouplingMap.from_grid(h,w),[i*w+j for i in range(h) for j in (range(w) if i%2==0 else reversed(range(w)))]
def route(x,seq,kind,seed=42):
 n=len(x);assert verify(x,seq,n);q=QuantumCircuit(n)
 for g in seq:q.cx(*divmod(g,n))
 c,path=topology(n,kind);edges=set(tuple(z) for z in c.get_edges());t=time.perf_counter()
 routed=transpile(q,coupling_map=c,basis_gates=['cx','swap'],optimization_level=0,initial_layout=list(range(n)),routing_method='sabre',seed_transpiler=seed,num_processes=1)
 dt=time.perf_counter()-t
 t=time.perf_counter();end=routed.layout.final_index_layout(filter_ancillas=True);assert sorted(end)==list(range(n))
 arr=[-1]*n
 for logical,physical in enumerate(end):arr[physical]=logical
 # restore logical labels via stable insertion on Hamiltonian path
 adapter=[]
 for i,p in enumerate(path):
  j=i
  while arr[path[j]]!=p:j+=1
  while j>i:
   a,b=path[j-1],path[j];arr[a],arr[b]=arr[b],arr[a];adapter.append((a,b));j-=1
 assert arr==list(range(n))
 native=[];ns=0;levels=[0]*n
 def emit(a,b):
  assert (a,b) in edges
  native.append(a*n+b);layer=max(levels[a],levels[b])+1;levels[a]=levels[b]=layer
 def swap(a,b):
  nonlocal ns
  ns+=1;emit(a,b);emit(b,a);emit(a,b)
 for op in routed.data:
  g=op.operation.name;a,b=(routed.find_bit(k).index for k in op.qubits)
  if g=='cx':emit(a,b)
  elif g=='swap':swap(a,b)
  else:raise ValueError(g)
 for a,b in adapter:swap(a,b)
 assert verify(x,native,n),(kind,end,seq[:3])
 cost=(len(native),max(levels),ns)
 return dict(cost=cost,route_time=dt,adapter_verify_time=time.perf_counter()-t,adapter_swaps=len(adapter),native_hash=hashlib.sha256(np.asarray(native,dtype='<u4').tobytes()).hexdigest(),native=native)
def pmh(x):
 # qiskit returns synthesis of matrix, archive row operation sequence reduces x to identity.
 q=synth_cnot_count_full_pmh(np.asarray(x,dtype=bool))
 seq=[q.find_bit(i.qubits[0]).index*len(x)+q.find_bit(i.qubits[1]).index for i in q.data]
 if verify(x,seq,len(x)):return seq
 seq.reverse();assert verify(x,seq,len(x));return seq
def pareto(xs):return {tuple(x) for x in xs if not any(y!=x and all(a<=b for a,b in zip(y,x)) for y in xs)}
def report(root,kind):
 n=root['width'];x=root['x'];name=root['name'];archive=root['archive'];dyn=root['dyn']
 families={}
 for family,seqs in [('alpha_raw',[c.get('raw') for c in dyn['arms']['alpha']['candidates']]),('alpha_full',archive['full_sequences']),('matched_full',[c.get('opt') for c in dyn['arms']['matched']['candidates']]),('pmh',[pmh(x)])]:
  rr=[]
  for i,s in enumerate(seqs):
   if s is None:continue
   # archive matched candidate opt may not be a valid sequence type: explicit check
   if not isinstance(s,list):continue
   if not verify(x,s,n):raise RuntimeError((name,family,i))
   r=route(x,s,kind);r.update(id=i,logical=len(s));rr.append(r)
  families[family]=rr
 full=families['alpha_full'];raw=families['alpha_raw'];raw8={r['id'] for r in sorted(raw,key=lambda r:(r['logical'],r['id']))[:8]};full8={r['id'] for r in sorted(full,key=lambda r:(r['logical'],r['id']))[:8]}
 front=pareto([tuple(r['cost']) for r in full])
 summaries={}
 for arm,rows in [('raw_top8',[r for r in full if r['id'] in raw8]),('compiled_top8',[r for r in full if r['id'] in full8]),('all_full',full),('all_raw',raw),('matched_full',families['matched_full']),('pmh',families['pmh'])]:
  if not rows:continue
  v=[tuple(r['cost']) for r in rows];p=pareto(v)
  summaries[arm]=dict(n=len(rows),front_count=len(p),exact_front_recall=len(front&p)/len(front),best=[min(x[k] for x in v) for k in range(3)],seconds=sum(r['route_time']+r['adapter_verify_time'] for r in rows),vectors=sorted(p))
 # preserve complete routed circuits only for nondominated witnesses (per family); raw costs and hashes for all others
 for arm,rs in families.items():
  p=pareto([tuple(r['cost']) for r in rs])
  for r in rs:
   if tuple(r['cost']) not in p:r.pop('native')
 return dict(name=name,width=n,topology=kind,families=families,summary=summaries)
def main():
 import argparse,concurrent.futures
 p=argparse.ArgumentParser();p.add_argument('--workers',type=int,default=4);p.add_argument('--only',type=str,default='both');a=p.parse_args()
 aa=json.load(gzip.open(A,'rt'));d=json.load(gzip.open(D,'rt'))+json.load(gzip.open(D64,'rt'));lookup={r['name']:r for r in d}
 roots=[dict(archive=r,dyn=lookup[r['name']],width=r['width'],name=r['name'],x=r['x']) for r in aa]
 jobs=[(r,k) for k in ('line','grid') if a.only in ('both',k) for r in roots];out=[]
 with concurrent.futures.ProcessPoolExecutor(a.workers) as ex:
  for f in concurrent.futures.as_completed([ex.submit(report,*arg) for arg in jobs]):
   z=f.result();out.append(z);print(z['width'],z['name'],z['topology'],{m:(v['exact_front_recall'],v['best']) for m,v in z['summary'].items()},flush=True)
   with gzip.open(P/f'results-{a.only}.json.gz','wt') as f:json.dump(dict(qiskit=qiskit.__version__,records=out),f,separators=(',',':'))
if __name__=='__main__':main()
