import sys,time,json,gzip,random,collections,concurrent.futures
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
if P.joinpath('live.py').exists():import live
else:
 sys.path.insert(0,str(P.parent/'paper1_shared_evidence_live_20261205'));import live
from live import scale
def ids(x):
 while x:
  b=x&-x;yield b.bit_length()-1;x^=b
def pack(x):
 return tuple(int.from_bytes(r.tobytes(),'little') for r in np.packbits(x,axis=1,bitorder='little'))
def packed_dynamic(z,p,cache,stats):
 n=len(z);rows=pack(z);cols=pack(z.T);mask=(1<<n)-1;l=[];r=[];order=sorted(range(n),key=p.__getitem__)
 def first(bits):
  return next(i for i in order if bits>>i&1) if bits.bit_count()**2>n else min(ids(bits),key=p.__getitem__)
 while mask.bit_count()>8:
  state=(rows,cols)
  if cache is not None and state in cache:
   costs,updates=cache[state];stats['state_hit']+=1
  else:
   costs=[];updates={}
   for j in ids(mask):
    rb=rows[j];cb=cols[j];cw=cb.bit_count();q=None
    if rb>>j&1: score=rb.bit_count()+cw-2
    else:
     q=None;score=None
    costs.append((j,score,q))
   # q can depend on permutation; cache only invariant data
   if cache is not None:
    costs=[(j,score if q is None else None,None) for j,score,q in costs];cache[state]=(costs,updates)
   stats['state_miss']+=1
  candidates=[]
  for j,score,q in costs:
   if score is None:
    q=first(cols[j]);score=(rows[q]^rows[j]).bit_count()+cols[j].bit_count()
   candidates.append((score,p[j],j,q))
  _,_,j,q=min(candidates)
  if (j,q) in updates:
   rows,cols,lg,rg=updates[j,q];stats['transition_hit']+=1
  else:
   rr=list(rows);cc=list(cols);bit=1<<j;lg=[];rg=[]
   if q is not None:
    rr[j]^=rr[q];lg.append((q,j))
    for d in ids(rows[q]):cc[d]^=bit
   targets=tuple(ids(cc[j]^bit))
   for i in targets:rr[i]^=rr[j]
   tr=cc[j]^bit
   for d in ids(rr[j]):cc[d]^=tr
   # pivot operations commute within left and within right phases.
   others=tuple(ids(rr[j]^bit))
   for i in others:cc[i]^=cc[j]
   ot=rr[j]^bit
   for d in ids(cc[j]):rr[d]^=ot
   rr[j]=cc[j]=0;rows,cols=tuple(rr),tuple(cc)
   lg=(tuple(lg),targets);rg=others
   if cache is not None:updates[j,q]=(rows,cols,lg,rg)
   stats['transition_miss']+=1
  mask^=1<<j
  l.extend((p[a],p[b]) for a,b in lg[0]);l.extend((p[j],p[i]) for i in sorted(lg[1],key=p.__getitem__))
  r.extend((p[i],p[j]) for i in sorted(rg,key=p.__getitem__))
 a=sorted(ids(mask),key=p.__getitem__)
 m=np.array([[rows[i]>>j&1 for j in a] for i in a],dtype=np.uint8)
 return l,m,r[::-1],[p[i] for i in a]
def prepare(x,seed,mode,stats):
 n=len(x);rng=np.random.default_rng(seed+100000);T=[];info={};uses=collections.defaultdict(dict);ori={};cs=collections.defaultdict(dict)
 for j in range(16):
  k=0 if j==0 else int(rng.integers(4));p=list(range(n)) if j==0 else rng.permutation(n).tolist()
  if k not in ori:ori[k]=scale.orient(x,k,list(range(n)))
  l,m,r,active=packed_dynamic(ori[k],p,cs[k] if mode=='shared' else None,stats)
  ps=[];b=live.mc(m);rid=('res',j);req=collections.Counter({rid:1});info[rid]=(m,b)
  for s in (l,r):
   q=[]
   for c in live.split(s):
    z=live.key(c);w=sorted({i for g in c for i in g});a=('chunk',z)
    if a not in info: info[a]=(z,live.bound(z[1],8))
    lb=info[a][1];q.append((a,w));req[a]+=1;b+=lb
   ps.append(q)
  for a,cnt in req.items():uses[a][j]=cnt
  T.append(dict(k=k,p=p,parts=ps,rid=rid,active=active,req=req,base=b))
 return T,info,uses
def digest(obj):
 import hashlib
 T,info,uses=obj
 z=[T,[(k,(v[0].tolist() if isinstance(v[0],np.ndarray) else v[0],v[1])) for k,v in info.items()],list(uses.items())]
 return hashlib.sha256(repr(z).encode()).hexdigest()
orig=live.prepare
def root(spec):
 n,kind,seed=spec;x,_=live.gen(n,kind,seed);out={};modes=['numpy','packed','shared'];random.Random(seed+n).shuffle(modes)
 for mode in modes:
  stats=collections.Counter();hs=[]
  def prep(x,seed):
   ret=orig(x,seed) if mode=='numpy' else prepare(x,seed,mode,stats)
   t=time.perf_counter();hs.append(digest(ret));stats['digest_time']=time.perf_counter()-t;return ret
  live.prepare=prep;res=live.arm(x,seed,'shared');res['audit_time']=stats.pop('digest_time');res['prep']-=res['audit_time'];res['wall']-=res['audit_time'];res['digest']=hs[0];res['stats']=dict(stats);out[mode]=res
 ref=out['numpy'];assert all((v['digest'],v['best'],v['id'],v['seq'])==(ref['digest'],ref['best'],ref['id'],ref['seq']) for v in out.values()),(spec,[(k,v['digest']) for k,v in out.items()])
 return dict(n=n,kind=kind,seed=seed,arms=out,order=modes)
if __name__=='__main__':
 specs=[(n,k,s) for n in (128,256) for k in ('local','block','shallow','dense') for s in (205142,205143)]
 out=[]
 with concurrent.futures.ProcessPoolExecutor(max_workers=8,initializer=scale.compiler_init) as pool:
  for row in pool.map(root,specs):
   out.append(row);print(row['n'],row['kind'],row['seed'],{k:round(v['prep'],4) for k,v in row['arms'].items()},flush=True)
   with gzip.open(P/'results.json.gz','wt') as f:json.dump(out,f,separators=(',',':'))
