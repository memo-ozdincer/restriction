import sys
from pathlib import Path
P=Path(__file__).parent
sys.path.insert(0,str(P.parent/'paper1_hardware_pareto_20261205'))
from run import *
from scale import direct_line
import random,concurrent.futures
P=Path(__file__).parent
def mutation(seq,n,r,commute=False):
 seq=seq.copy();ops=['commute'] if commute else ['commute','insert','delete']
 op=r.choice(ops)
 if op=='commute':
  for _ in range(16):
   i=r.randrange(len(seq)-1);a,b=divmod(seq[i],n);c,d=divmod(seq[i+1],n)
   if b!=c and d!=a and seq[i]!=seq[i+1]:seq[i],seq[i+1]=seq[i+1],seq[i];return seq,('commute',i)
 elif op=='insert':
  i=r.randrange(len(seq)+1);a,b=r.sample(range(n),2);g=a*n+b;seq[i:i]=[g,g];return seq,('insert',i,g)
 else:
  loc=[i for i in range(len(seq)-1) if seq[i]==seq[i+1]]
  if loc:
   i=r.choice(loc);g=seq[i];del seq[i:i+2];return seq,('delete',i,g)
 return mutation(seq,n,r,True) if not commute else (seq,('noop',))
def runone(root):
 x=root['x'];n=root['width'];seq=min((s for s in root['full_sequences'] if s is not None),key=len);assert verify(x,seq,n)
 kinds=['seed_sweep','random_neutral','adaptive_neutral','adaptive_commute'];out={}
 for k in kinds:
  t=time.perf_counter();rng=random.Random(20261205);parent=seq;best=None;winner=None;history=[]
  for i in range(64):
   s=seq if i==0 or k=='seed_sweep' else parent if k.startswith('adaptive') else seq
   muts=[]
   if i>0 and k!='seed_sweep':
    for j in range(1+i%2):s,m=mutation(s,n,rng,k=='adaptive_commute');muts.append(m)
   assert verify(x,s,n)
   seed=42+i if k=='seed_sweep' else 42;rr=route(x,s,'grid',seed)
   h=dict(cost=rr['cost'],logical=len(s),seed=seed,muts=muts,route_time=rr['route_time'],adapter_verify_time=rr['adapter_verify_time'],accepted=False)
   key=tuple(rr['cost'][:2])
   if best is None or key<best:
    best=key;winner=dict(seq=s,route=rr,trial=i);h['accepted']=True
    if k.startswith('adaptive'):parent=s
   history.append(h)
  out[k]=dict(best=winner,history=history,seconds=time.perf_counter()-t)
 # Replay every winner (selected based on seed42 or different seed) on fresh common seeds43..50? seed sweep has overlap; use 2042..2049 strictly fresh.
 replay={}
 for k in kinds:
  s=out[k]['best']['seq'];ls=[]
  for j in range(2042,2050):
   z=route(x,s,'grid',j);ls.append(z['cost'])
  replay[k]=ls
 kms=direct_line(x,'grid')
 return dict(name=root['name'],width=n,base=seq,arms=out,replay=replay,kms=kms)
if __name__=='__main__':
 rs=json.load(gzip.open(A,'rt'));rs=[r for r in rs if r['width'] in (16,32)]
 out=[]
 with concurrent.futures.ProcessPoolExecutor(4) as ex:
  for f in concurrent.futures.as_completed([ex.submit(runone,r) for r in rs]):
   z=f.result();out.append(z);print(z['name'],z['width'],{k:v['best']['route']['cost'] for k,v in z['arms'].items()},'kms',z['kms']['cost'],flush=True)
   with gzip.open(P/'results.json.gz','wt') as f:json.dump(out,f,separators=(',',':'))
