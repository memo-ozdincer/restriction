import json,itertools,collections
from pathlib import Path
from itertools import combinations
orig=[int(x,16) for x in Path('published31.txt').read_text().splitlines()[1:]]
claim=json.load(open('plateau.json'))[-1];mobile=claim['mobile'];frozen=set(range(159))-set(mobile)
# Triple indexes: a 6-set is in conflict iff any of its 20 triples is already covered.
pointsets=[{i for i in range(31) if w>>i&1} for w in orig]
ledger={}
for index,word in enumerate(pointsets):
 for triple in combinations(sorted(word),3):
  assert triple not in ledger
  ledger[triple]=1<<index
frozen_bits=sum(1<<i for i in frozen)
inside=[];external=[];small=collections.defaultdict(list);n=0
for word in combinations(range(31),6):
 mask=0
 for t in combinations(word,3):mask|=ledger.get(t,0)
 n+=1
 relevant=mask&frozen_bits
 if relevant.bit_count()<=1 or mask.bit_count()<=2:
  w=sum(1<<i for i in word)
  if not relevant:inside.append(w)
  if relevant.bit_count()==1 and w!=orig[relevant.bit_length()-1]:external.append(w)
  if mask.bit_count()<=2:small[mask].append(w)
assert set(inside)==set(claim['inside']) and len(external)==claim['outside'] and n==736281
endpoints=set();dist=collections.Counter()
for i,j in combinations(range(159),2):
 bi,bj=1<<i,1<<j
 allowed=[x for k in [0,bi,bj,bi|bj] for x in small[k] if x not in [orig[i],orig[j]]]
 for a,b in combinations(allowed,2):
  if (a&b).bit_count()<=2:endpoints.add((i,j,min(a,b),max(a,b)))
# second graph representation: each compared word is a python set of points.
pos={x:i for i,x in enumerate(inside)}
points=[{i for i in range(31) if x>>i&1} for x in inside]
newpoints=[{i for i in range(31) if x>>i&1} for x in external]
conf=[{i for i,w in enumerate(points) if len(u&w)>2} for u in points]
external_conf=[{i for i,w in enumerate(points) if len(u&w)>2} for u in newpoints]
start=frozenset(pos[orig[i]] for i in mobile)
seen={start};stack=[start];edges=0
while stack:
 state=stack.pop()
 assert all(state & unavail for unavail in external_conf)
 for j,c in enumerate(conf):
  if j in state:continue
  offending=c&state
  assert offending, 'free addition'
  if len(offending)!=1:continue
  edges+=1;nxt=(state-offending)|{j}
  if nxt not in seen:seen.add(nxt);stack.append(nxt)
assert edges==claim['directed_edges'] and len(seen)==claim['states']
def hist(code):return sorted(sum(w>>i&1 for w in code) for i in range(31))
def signature(code):
 return sorted(sum(((w>>i)&(w>>j)&1) for w in code) for i,j in combinations(range(31),2))
def neigh(code):
 used={t for w in code for t in combinations([i for i in range(31) if w>>i&1],3)}
 # A full 6-subset whose triples are all unused is a legal free addition.
 def enumerate_blocks(cur,rem):
  if len(cur)==6:return [cur]
  out=[]
  for index,p in enumerate(rem):
   if len(cur)+len(rem)-index<6:break
   if all((a,b,p) not in used for a,b in combinations(cur,2)):out+=enumerate_blocks(cur+[p],rem[index+1:])
  return out
 return enumerate_blocks([],list(range(31)))
oldhist=hist(orig);oldsig=signature(orig);examples=[];outside=0;inequivalent=0;flatvariants=set()
for s in seen:flatvariants.add(tuple(sorted([orig[i] for i in frozen]+[inside[i] for i in s])))
# Invariant of both individual and pair incidence degrees, shared under every point relabeling.
import numpy as np
labels=[(i,j) for i in range(31) for j in range(i,31)]
def incidence(w):return [w>>i & w>>j & 1 for i,j in labels]
base=np.array([incidence(orig[i]) for i in frozen],dtype=np.int16).sum(axis=0)
inc=np.array([incidence(w) for w in inside],dtype=np.int16)
diag=[k for k,(i,j) in enumerate(labels) if i==j]; rest=[k for k,(i,j) in enumerate(labels) if i!=j]
def sig(row):return np.sort(row[diag]).tobytes()+np.sort(row[rest]).tobytes()
component_signatures={sig(base+inc[list(state)].sum(axis=0)) for state in seen}
new_rows=[]
for i,j,a,b in sorted(endpoints):
 state=tuple(sorted(set(orig)-{orig[i],orig[j]}|{a,b}))
 assert all((u&v).bit_count()<=2 for u,v in combinations(state,2))
 if state in flatvariants:continue
 outside+=1;different=hist(state)!=oldhist or signature(state)!=oldsig
 inequivalent+=different
 novel=sig(np.asarray([incidence(v) for v in state]).sum(axis=0)) not in component_signatures
 # Every free word must have conflicted only with the two removed words in the root.
 allowed=set(small[0]+small[1<<i]+small[1<<j]+small[(1<<i)|(1<<j)])
 free=[x for x in allowed if x!=a and x!=b and (x&a).bit_count()<=2 and (x&b).bit_count()<=2]
 new_rows.append(dict(i=i,j=j,a=a,b=b,novel_invariant=novel,free=free))
 if len(examples)<6:
  e=dict(removed=[orig[i],orig[j]],inserted=[a,b],different=different,free=neigh(state))
  examples.append(e)
print('outside',outside,'all',len(endpoints),'inequiv',inequivalent,'examples',examples[:1],flush=True)
Path('audit.json').write_text(json.dumps(dict(universe=n,states=len(seen),directed_edges=edges,
 two_word_replacements=len(endpoints),outside=outside,invariant_differs=inequivalent,component_signatures=len(component_signatures),new_rows=new_rows,examples=examples),indent=1)+'\n')
