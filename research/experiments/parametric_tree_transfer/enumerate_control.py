"""Generic arithmetic-chain semantic enumeration, exact conjunction oracle."""
import hashlib,json,time,itertools
from pathlib import Path
import numpy as np
from run import TRAIN,TEST,audit,inputs,evalp,BINARY_INT,ALL

MAX_DEPTH=3
MAX_TERMS=65000
ops=BINARY_INT
consts=np.array([x for x in ALL if isinstance(x,int)],dtype=np.int64)
# Cache native exact n=5 checker for all possible graphs, not a witness input.
lut=np.array([audit(5,np.array([(b>>i)&1 for i in range(10)],dtype=bool)) for b in range(1024)])
bits=1<<np.arange(10,dtype=np.int64)
env={k:np.concatenate([np.broadcast_to(v,inputs(n)[0].shape) for n in TRAIN for v in [inputs(n)[0] if k=='i' else inputs(n)[1] if k=='j' else n]]) for k in ['i','j','n']}
length=len(env['i'])
atoms=[(('v',c),env[c].copy() if isinstance(c,str) else np.full(length,c,dtype=np.int64)) for c in ALL]
def operation(op,a,b):
 if op=='+':return np.clip(a+b,-100000,100000)
 if op=='-':return np.clip(a-b,-100000,100000)
 if op=='*':return np.clip(a*b,-100000,100000)
 if op=='%':return a%np.where(b==0,1,b)
 if op=='//':return a//np.where(b==0,1,b)
 if op=='min':return np.minimum(a,b)
 if op=='max':return np.maximum(a,b)
 if op=='xor':return np.bitwise_xor(a,b)
 if op=='band':return np.bitwise_and(a,b)
 raise ValueError(op)
def main():
 t0=time.monotonic()
 checked=lut.size;terms=0;first_positive=None;positive=0;best=None;levels=[]
 rng=np.random.default_rng(730)
 seen=set();frontier=[]
 def check(expr,v):
  nonlocal checked,first_positive,positive,best
  codes=(v[:10,None]==consts) .T @ bits
  checked+=len(codes)
  for ix in np.flatnonzero(lut[codes]):
   t=('==',expr,('v',int(consts[ix])))
   positive+=1
   if first_positive is None:first_positive=t
   hits=[1]
   for n in TRAIN[1:]:
    from run import edges
    checked+=1;hits.append(int(audit(n,edges(t,n))))
    if not hits[-1]:break
   if sum(hits)==len(TRAIN):best=t;return True
  return False
 for t,a in atoms:
  key=a.astype(np.int32).tobytes()
  if key not in seen:
   seen.add(key);frontier.append((t,a));terms+=1
   if check(t,a):break
 for depth in range(1,MAX_DEPTH+1):
  if best is not None:break
  following=[]
  # Stable seed-shuffled ordering, not hand-tuned to known construction.
  specs=list(itertools.product(range(len(atoms)),ops,(0,1)))
  rng.shuffle(specs)
  perm=rng.permutation(len(frontier))
  attempts=0
  for j in perm:
   t,a=frontier[j]
   for k,op,reverse in specs:
    u,b=atoms[k]
    v=operation(op,b,a) if reverse else operation(op,a,b);attempts+=1
    key=v.astype(np.int32).tobytes()
    if key in seen:continue
    seen.add(key);terms+=1
    expr=(op,u,t) if reverse else (op,t,u)
    if check(expr,v):break
    following.append((expr,v))
    if len(following)>=MAX_TERMS:break
   if best is not None or len(following)>=MAX_TERMS:break
  levels.append(dict(depth=depth,attempts=attempts,unique=len(following),checks=checked,positive_n5=positive))
  print(levels[-1],flush=True)
  frontier=following
 data=dict(best=best,first_positive=first_positive,terms=terms,checks=checked,positive_n5=positive,levels=levels,
 train=evalp(best,TRAIN) if best else None,heldout=evalp(best,TEST) if best else None,
 heldout_calls=len(TEST) if best else 0,elapsed=time.monotonic()-t0,
 source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
 Path(__file__).with_name('enumeration.json').write_text(json.dumps(data,indent=2))
 print(data,flush=True)
if __name__=='__main__':main()
