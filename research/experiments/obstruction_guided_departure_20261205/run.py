import itertools as it, random, time, json, math, argparse
from pathlib import Path
from collections import Counter
import numpy as np
P=Path(__file__).parent
def triples(n):return [sum(1<<i for i in t) for t in it.combinations(range(n),3)]
def valid(c):return len(set(c))==len(c) and all((a&b).bit_count()<=1 for a,b in it.combinations(c,2))
def known(n):
 if n==15:return sorted(set(sum(1<<(v-1) for v in (a,b,a^b)) for a,b in it.combinations(range(1,16),2)))
 # cyclic STS: choose representatives whose unordered mod-n difference sets partition 1..(n-1)/2.
 options=[]
 for a,b in it.combinations(range(1,n),2):
  ds=tuple(sorted(min(v,n-v) for v in (a,b,(b-a)%n)))
  if len(set(ds))==3:options.append((ds,(0,a,b)))
 def search(rem,chosen):
  if not rem:return chosen
  d=min(rem)
  for ds,q in options:
   if d in ds and set(ds)<=rem:
    got=search(rem-set(ds),chosen+[q])
    if got:return got
 b=search(set(range(1,(n+1)//2)),[])
 assert b
 return sorted(set(sum(1<<((i+j)%n) for i in q) for q in b for j in range(n)))
def pools(U,c):
 # each word's precise original blocker mask; identity word blocks itself
 arr=[]
 for w in U:
  mask=0
  for i,v in enumerate(c):
   if (w&v).bit_count()>1:mask|=1<<i
  arr.append((w,mask))
 return arr
def finish(pool,k):
 nodes=0
 # same exact completed clique search for all arms; all candidate words allowed.
 def rec(cands,need):
  nonlocal nodes
  nodes+=1
  if need==0:return []
  if len(cands)<need:return None
  for i,v in enumerate(cands):
   if len(cands)-i<need:break
   r=rec([u for u in cands[i+1:] if (v&u).bit_count()<=1],need-1)
   if r is not None:return [v]+r
  return None
 return rec(pool,k+1),nodes
def make_root(U,rng):
 c=[]
 for w in rng.sample(U,len(U)):
  if all((w&v).bit_count()<=1 for v in c):c.append(w)
 count=0
 while True:
  b=pools(U,c)
  assert all(m for w,m in b),'greedy no longer maximal'
  grouped={i:[] for i in range(len(c))}
  for w,m in b:
   if m.bit_count()==1:grouped[m.bit_length()-1].append(w)
  nxt=None
  for i in rng.sample(range(len(c)),len(c)):
   v,nn=finish(grouped[i],1)
   if v is not None:
    nxt=[w for j,w in enumerate(c) if i!=j]+v;break
  if nxt is None:return sorted(c),count
  c=nxt;count+=1
  # maximal closure because new words can open additions
  for w in rng.sample(U,len(U)):
   if all((w&v).bit_count()<=1 for v in c):c.append(w)
def experiment(U,c,seed,K=3,budget=64):
 t=time.perf_counter(); b=pools(U,c); prep=time.perf_counter()-t
 # Exact certificate of no free/one-release improvement
 assert all(m for _,m in b)
 assert all(finish([w for w,m in b if m & ~(1<<j)==0],1)[0] is None for j in range(len(c)))
 b=[(w,m) for w,m in b if m.bit_count()<=K]
 cset=set(c); ext=[(w,m) for w,m in b if w not in cset]
 # exact release candidate lists, group by mask; masks include all original words
 masks=[sum(1<<i for i in a) for a in it.combinations(range(len(c)),K)]
 groups={}
 for w,m in b:groups.setdefault(m,[]).append(w)
 # candidate availability is conventional lookahead. Pair compatibility evidence
 # measures matching co-obligations, not actual complete-clique answer.
 t=time.perf_counter()
 counts={m:len(ws) for m,ws in groups.items()}
 def subs(m):
  q=m
  while q:
   yield q;q=(q-1)&m
 avail={m:sum(counts.get(q,0) for q in subs(m)) for m in masks}
 avtime=time.perf_counter()-t
 t=time.perf_counter()
 evidence=Counter()
 for i,(a,ma) in enumerate(ext):
  for z,mz in ext[i+1:]:
   g=ma|mz
   if g.bit_count()<=K and (a&z).bit_count()<=1:evidence[g]+=1
 joint={m:sum(evidence.get(q,0) for q in subs(m)) for m in masks}
 jointtime=time.perf_counter()-t
 rng=random.Random(seed); shuffled=rng.sample(masks,len(masks))
 # Tie randomization fixed across identical-score policies
 orders={"random":shuffled,"availability":sorted(shuffled,key=lambda m:-avail[m]),"obligation":sorted(shuffled,key=lambda m:(-joint[m],-avail[m]))}
 out={}
 for method in ("random","availability","obligation","weighted_adaptive"):
  t=time.perf_counter();nodes=0;attempts=[];witness=None
  left=list(shuffled);penalty=Counter();nrng=random.Random(seed+914)
  for j in range(min(budget,len(masks))):
   if method=="weighted_adaptive":
    ws=[(avail[m]**2)/(1+sum(penalty.get(q,0) for q in subs(m) if q.bit_count()==1)) for m in left]
    m=nrng.choices(left,weights=ws,k=1)[0];left.remove(m)
   else:m=orders[method][j]
   pool=[w for q in subs(m) for w in groups.get(q,())];got,nn=finish(pool,K);nodes+=nn
   attempts.append(dict(release=m,pool=len(pool),nodes=nn,result=got is not None))
   if got is not None:
    end=[w for i,w in enumerate(c) if not m>>i&1]+got
    assert len(end)==len(c)+1 and valid(end);witness=end;break
   for q in subs(m):
    if q.bit_count()==1:penalty[q]+=1
  seconds=time.perf_counter()-t
  overhead=(avtime if method in ("availability","obligation","weighted_adaptive") else 0)+(jointtime if method=="obligation" else 0)
  out[method]=dict(witness=witness,attempts=attempts,nodes=nodes,seconds=seconds+prep+overhead,search_seconds=seconds,score_seconds=overhead)
 return dict(seed=seed,root=c,mask_count=len(masks),candidate_count=len(b),prep_seconds=prep,exact_zero_one_certificate=True,arms=out)
def main():
 p=argparse.ArgumentParser();p.add_argument("--n",type=int,required=True);p.add_argument("--roots",type=int,default=24);a=p.parse_args()
 n=a.n;U=triples(n);ref=known(n);assert len(ref)==n*(n-1)//6 and valid(ref)
 records=[]
 for s in range(a.roots*5):
  rng=random.Random(20261205+n*10000+s);c,count=make_root(U,rng)
  if len(c)==len(ref):continue
  r=experiment(U,c,seed=s+n*10000);r["one_move_repairs"]=count; records.append(r)
  print(n,s,len(c),{m:len(v["attempts"]) if v["witness"] else None for m,v in r["arms"].items()},flush=True)
  (P/f"results-{n}.json").write_text(json.dumps(dict(n=n,known=ref,records=records)))
  if len(records)>=a.roots:break
if __name__=="__main__":main()
