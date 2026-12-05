"""Exact same fixed-order barriered Qiskit SABRE policy, preserve verified routes."""
import json,sys,time,signal,concurrent.futures as cf
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'consequence_routing'))
from run import replay
from meeting import plan,deploy
from qiskit import QuantumCircuit
from qiskit.transpiler import CouplingMap,PassManager
from qiskit.transpiler.passes import SabreSwap

def one(row):
 n=row['n'];g=[tuple(p) for p in row['interactions']];name=row['name'];out=dict(name=name)
 # 8 fixed ordered SABRE seeds; gate index ledger reduces old O(m²) accounting to O(m)
 qc=QuantumCircuit(n)
 for a,b in g:qc.cx(a,b);qc.barrier()
 paths=[];t=time.perf_counter()
 for seed in range(8):
  routed=PassManager(SabreSwap(CouplingMap.from_line(n),heuristic='decay',seed=seed,trials=1)).run(qc)
  path=[];line=list(range(n));i=0
  for op in routed.data:
   wires=[routed.find_bit(q).index for q in op.qubits]
   if op.operation.name=='swap':
    a,b=wires;assert abs(a-b)==1;path.append(min(a,b));line[a],line[b]=line[b],line[a]
   elif op.operation.name=='cx':
    assert tuple(line[x] for x in wires)==g[i];path.append('gate');i+=1
  cost=replay(n,g,path);paths.append(dict(seed=seed,cost=cost,events=path))
 out['ordered_sabre']=paths;out['ordered_sabre_seconds']=time.perf_counter()-t
 Path(HERE/'baseline_out').mkdir(exist_ok=True)
 dest=HERE/'baseline_out'/(name+'.json');dest.write_text(json.dumps(out,separators=(',',':'))+'\n')
 # h4 cost comparison as registered, cap30s (all time charged).
 signal.signal(signal.SIGALRM,lambda s,f:(_ for _ in ()).throw(TimeoutError()))
 t=time.perf_counter()
 try:
  signal.alarm(30);h4=plan(n,g,4);out['h4']=h4
 except TimeoutError:out['h4_error']='30s timeout'
 finally:signal.alarm(0)
 out['h4_seconds']=time.perf_counter()-t
 dest.write_text(json.dumps(out,separators=(',',':'))+'\n')
 print(name,min(p['cost'] for p in paths),out.get('h4',{}).get('cost'),out['ordered_sabre_seconds'],flush=True)
 return name

if __name__=='__main__':
 rows=[r for r in json.load(open(HERE/'inputs.json')) if 'error' not in r]
 with cf.ProcessPoolExecutor(max_workers=6) as ex:list(ex.map(one,rows))
