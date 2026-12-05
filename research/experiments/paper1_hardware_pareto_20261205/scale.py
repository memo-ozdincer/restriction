from run import *
from qiskit.synthesis import synth_cnot_depth_line_kms
def direct_line(x,kind):
 n=len(x);couple,path=topology(n,kind);orig=np.asarray(x,dtype=bool)[np.ix_(path,path)];t=time.perf_counter();q=synth_cnot_depth_line_kms(orig);synth=time.perf_counter()-t
 seq=[path[q.find_bit(op.qubits[0]).index]*n+path[q.find_bit(op.qubits[1]).index] for op in q.data]; 
 if not verify(x,seq,n):seq.reverse()
 assert verify(x,seq,n)
 edges=set(map(tuple,couple.get_edges()));levels=[0]*n
 for g in seq:
  a,b=divmod(g,n);assert (a,b) in edges;lv=max(levels[a],levels[b])+1;levels[a]=levels[b]=lv
 return dict(cost=[len(seq),max(levels),0],synthesis_time=synth,native=seq)
def native_target(n,kind,typ):
 _,path=topology(n,kind)
 if typ=='prefix': seq=[path[i]*n+path[i+1] for i in range(n-1)]
 else:
  rng=np.random.default_rng(20261205+n)
  edges=list(topology(n,kind)[0].get_edges());seq=[]
  for k in range(6):
   seen=set()
   for i in rng.permutation(len(edges)):
    a,b=edges[i]
    if a not in seen and b not in seen:seen.add(a);seen.add(b);seq.append(a*n+b)
 x=np.eye(n,dtype=np.uint8)
 for g in reversed(seq):a,b=divmod(g,n);x[b]^=x[a]
 assert verify(x,seq,n)
 return x,seq
def frame_pmh(x,p):
 n=len(x);a=np.asarray(x)[np.ix_(p,p)];z=pmh(a);s=[int(p[i])*n+int(p[j]) for i,j in map(lambda k:divmod(k,n),z)];assert verify(x,s,n);return s
def scale(n,kind,typ):
 x,known=native_target(n,kind,typ);r=np.random.default_rng(20261205+n*10);c=[]
 for i in range(13):
  p=np.arange(n) if i==0 else r.permutation(n)
  t=time.perf_counter();s=frame_pmh(x,p);dt=time.perf_counter()-t
  z=route(x,s,kind);z.update(id=i,logical=len(s),synthesis_time=dt);c.append(z)
 front=pareto([tuple(r['cost']) for r in c]);ctrl={}
 for k,rr in [('raw_top4',sorted(c,key=lambda r:r['logical'])[:4]),('raw_top8',sorted(c,key=lambda r:r['logical'])[:8]),('all',c)]:
  p=pareto([tuple(r['cost']) for r in rr]);ctrl[k]=dict(front_count=len(p),recall=len(p&front)/len(front),best=[min(r['cost'][j] for r in rr) for j in range(3)],time=sum(r['route_time']+r['adapter_verify_time']+r['synthesis_time'] for r in rr))
 for z in c:
  if tuple(z['cost']) not in front:z.pop('native')
 kms=direct_line(x,kind)
 return dict(width=n,topology=kind,task=typ,summary=ctrl,kms=kms,known=known,candidates=c)
if __name__=='__main__':
 from concurrent.futures import ProcessPoolExecutor,as_completed
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--workers',default=2,type=int);p.add_argument('--archive',action='store_true');a=p.parse_args()
 rec=[]
 if a.archive:
  for root in json.load(gzip.open(A,'rt')):
   for k in ('line','grid'):
    z=direct_line(root['x'],k);z.update(name=root['name'],width=root['width'],topology=k);rec.append(z)
  with gzip.open(P/'kms-archive.json.gz','wt') as f:json.dump(rec,f,separators=(',',':'))
 else:
  with ProcessPoolExecutor(a.workers) as ex:
   for f in as_completed([ex.submit(scale,n,k,t) for n in (128,256) for k in ('line','grid') for t in ('prefix','sparse')]):
    z=f.result();rec.append(z);print(z['width'],z['topology'],z['task'],z['summary'],z['kms']['cost'],len(z['known']),flush=True)
    with gzip.open(P/'large.json.gz','wt') as f:json.dump(rec,f,separators=(',',':'))
