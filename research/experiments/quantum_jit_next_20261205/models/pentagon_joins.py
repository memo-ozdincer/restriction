from parallel import run
import itertools as it,json,time
for n,parts in [(7,[2]),(7,[1,1]),(8,[3]),(8,[2,1])]:
 E={(0,1),(1,2),(2,3),(3,4),(0,4)}
 E|={(i,j)for i in range(5)for j in range(5,n)}
 offset=5;part_id={}
 for k,b in enumerate(parts):
  for v in range(offset,offset+b):part_id[v]=k
  offset+=b
 E|={(i,j)for i,j in it.combinations(range(5,n),2)if part_id[i]!=part_id[j]}
 t=time.monotonic();r=run(n,sorted(E));r.update(parts=parts,seconds=time.monotonic()-t)
 print(json.dumps(r),flush=True)
