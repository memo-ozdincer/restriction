import subprocess,json,random,collections,hashlib
from pathlib import Path
from itertools import combinations
orig=[int(l,16) for l in Path('published31.txt').read_text().splitlines()[1:]]
audit=json.loads(Path('audit.json').read_text())
if 'new_rows' not in audit:raise SystemExit('await audit')
roots=[sorted(set(orig)-{orig[r['i']],orig[r['j']]}|{r['a'],r['b']}) for r in audit['new_rows']]
rng=random.Random(20261203)
def encoded(code):return '$BASE=16\n'+'\n'.join(format(w,'X') for w in code)+'\n'
def scan(seed):
 root=roots[seed];candidate_roots=[set(ws) for ws in roots];sroot=set(root)
 changed=set()
 steps=[]
 while True:
  raw=subprocess.check_output(['/tmp/rrl-code-frontier',*map(str,sorted(changed))],input=encoded(root).encode())
  inside=[];ext=[]
  for line in raw.splitlines():
   w,b=map(int,line.split())
   if b<0:inside.append(w)
   elif w!=root[b]:ext.append((w,b))
  def mask(w):return sum(1<<i for i,v in enumerate(inside) if (w&v).bit_count()>2)
  stats={};start=sum(1<<inside.index(root[j]) for j in changed)
  todo=collections.deque([start]);seen={start};conf=[mask(w) for w in inside];outer=[(mask(w),b) for w,b in ext]
  new=set();related=[];fixed=sroot-{root[j] for j in changed}
  where={sum(1<<inside.index(w) for w in s-fixed):i for i,s in enumerate(candidate_roots) if fixed<=s and s-fixed<=set(inside)}
  sampled=[];total=0;edge=0;mh=collections.Counter()
  while todo:
   state=todo.popleft()
   if state in where:related.append(where[state])
   new.update(b for m,b in outer if not state&m)
   if new:break
   seen_degree=0;total+=1;mh[(start&~state).bit_count()]+=1
   if len(sampled)<512:sampled.append(state)
   else:
    j=rng.randrange(total)
    if j<512:sampled[j]=state
   for j,m in enumerate(conf):
    if state>>j&1:continue
    overlap=m&state
    if overlap==0:
     words=sorted(fixed|{v for l,v in enumerate(inside) if state>>l&1}|{inside[j]})
     assert len(words)==160 and all((a&b).bit_count()<=2 for a,b in combinations(words,2))
     Path('candidate.json').write_text(json.dumps(words));return dict(hit=True,seed=seed)
    if overlap&(overlap-1):continue
    nxt=state^overlap|(1<<j);edge+=1
    if nxt not in seen:seen.add(nxt);todo.append(nxt)
   if len(seen)>=100000:break
  steps.append([len(changed),len(seen),len(new)])
  if new:
   changed|=new;continue
  return dict(seed=seed,states=len(seen),edges=edge,exhaustive=not bool(todo),mobile=sorted(changed),related=related,steps=steps,dist=mh,frozen=sorted(fixed),inside=inside,sampled=[str(s) for s in sampled])
seen=set()
with open('components.jsonl','w') as out:
 for i in range(len(roots)):
  if i in seen:continue
  r=scan(i);print(json.dumps(r),file=out,flush=True)
  print(i,r.get('states'),r.get('exhaustive'),r.get('related'),flush=True)
  if r.get('exhaustive'):seen.update(r['related'])
  if r.get('hit'):break
