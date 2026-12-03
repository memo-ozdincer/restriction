import itertools,json,random,sys
from collections import defaultdict,Counter
from pathlib import Path
from itertools import combinations
r=random.Random(20261203)
code=[int(x,16) for x in Path('published31.txt').read_text().splitlines()[1:]]
by=defaultdict(list)
for line in sys.stdin:
 x,*ids=map(int,line.split())
 by[tuple(ids)].append(x)
small=list(by); index=defaultdict(list)
for s in small:
 for i in s:index[i].append(s)
def clique(candidates,cap):
 def go(remaining,chosen):
  if len(chosen)==cap:return chosen
  while len(chosen)+len(remaining)>=cap:
   v=remaining.pop()
   res=go([w for w in remaining if (w&v).bit_count()<=2],chosen+[v])
   if res:return res
 return go(list(candidates),[])
def solve(s):
 c=[x for k in range(1,min(len(s),6)+1) for t in combinations(s,k) for x in by.get(t,[])]
 return clique(c,len(s)+1)
seen=set(); outcomes=Counter()
def probe(s):
 if s in seen:return
 seen.add(s);found=solve(s);outcomes[len(s)]+=1
 if found:
  words=[x for i,x in enumerate(code) if i not in s]+found
  assert len(words)>159 and all((a&b).bit_count()<=2 for a,b in combinations(words,2))
  Path('candidate.json').write_text(json.dumps(words)); print('HIT',len(words),s,flush=True);return True
for s in sorted(small,key=len):
 if probe(s):break
else:
 for t in range(150000):
  a=r.choice(small);b=r.choice(index[r.choice(a)])
  s=tuple(sorted(set(a)|set(b)))
  if len(s)<=8 and probe(s):break
print(len(seen),outcomes);Path('repair.json').write_text(json.dumps(dict(counts=outcomes,hit=Path('candidate.json').exists()))+'\n')
