from collections import defaultdict,Counter
from itertools import combinations
import json,random,subprocess
from pathlib import Path
rng=random.Random(20261203)
comps=[json.loads(l) for l in Path('components.jsonl').read_text().splitlines()]
# Each individual state has the same marginal inclusion probability: first allocate
# component IDs by population without replacement, then subsample its uniform reservoir.
ids=rng.sample([i for i,r in enumerate(comps) for _ in range(r['states'])],512)
per=Counter(ids);tested=0;hist=Counter();rows=[]
for idx,num in sorted(per.items()):
 r=comps[idx];states=rng.sample(r['sampled'],num);fixed=r['frozen'];inc=r['inside']
 pool=list(map(int,subprocess.check_output(['/tmp/rrl-code-frozen'],input=(' '.join(map(str,fixed))).encode()).split()))
 U=fixed+inc; offset=len(fixed);fixedmask=(1<<offset)-1
 masks=[sum(1<<j for j,v in enumerate(U) if (w&v).bit_count()>2) for w in pool]
 umap={w:i for i,w in enumerate(U)}
 for packed in states:
  state=fixedmask|(int(packed)<<offset); hits=defaultdict(list)
  for i,(w,block) in enumerate(zip(pool,masks)):
   if w in umap and (state>>umap[w])&1:continue
   b=state&block
   if b.bit_count()<=2:hits[b].append(w)
  assert not hits[0]
  twos=[b for b in hits if b.bit_count()==2];good=0
  for b in twos:
   t=b&-b;s=b^t;l=hits[b]+hits[t]+hits[s]
   for a,c,d in combinations(l,3):
    if max((a&c).bit_count(),(a&d).bit_count(),(c&d).bit_count())<=2:
     words=[x for j,x in enumerate(U) if (state&~b)>>j&1]+[a,c,d]
     assert len(set(words))==len(words)==160 and all((x&y).bit_count()<=2 for x,y in combinations(words,2))
     Path('candidate.json').write_text(json.dumps(words));good+=1;break
   if good:break
  hist[good]+=1;tested+=1;rows.append(dict(seed=r['seed'],state=packed,examined_pairs=len(twos),hit=good))
  if good:break
 if good:break
print(tested,hist);Path('second.json').write_text(json.dumps(rows)+'\n')
