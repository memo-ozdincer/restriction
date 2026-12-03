from pathlib import Path
from collections import Counter,deque
import json,subprocess
codes=Path('published31.txt').read_text()
orig=[int(x,16) for x in codes.splitlines()[1:]]
changed=set()
for p in Path('.').glob('walk-*-0.txt'):
 for line in p.read_text().splitlines():
  _,_,_,_,_,x,*removed=map(int,line.split())
  changed.update(orig.index(o) for o in removed if o in orig)
def extract(bits):
 while bits:
  b=bits & -bits
  yield b.bit_length()-1
  bits^=b
def search():
 raw=subprocess.check_output(['/tmp/rrl-code-frontier',*map(str,sorted(changed))],input=codes.encode())
 inside=[];edge=[]; labels=[]
 for line in raw.splitlines():
   w,b=map(int,line.split())
   if b<0:inside.append(w)
   elif w!=orig[b]:edge.append(w);labels.append(b)
 def mask(x):return sum(1<<j for j,v in enumerate(inside) if (v&x).bit_count()>2)
 conflicts=list(map(mask,inside));outer=list(map(mask,edge))
 start=sum(1<<inside.index(orig[i]) for i in changed)
 seen={start};todo=deque([start]);hist=Counter();degree=Counter();nedge=0
 while todo:
  state=todo.popleft();hist[(start&~state).bit_count()]+=1
  newly=set(labels[j] for j,m in enumerate(outer) if not m&state)
  if newly:return dict(enlarge=sorted(newly),states=len(seen),mobile=sorted(changed))
  cnt=0
  for j,m in enumerate(conflicts):
   if (state>>j)&1:continue
   y=m&state
   if y==0:
    full=[x for i,x in enumerate(orig) if i not in changed]+[inside[i] for i in extract(state)]+[inside[j]]
    Path('candidate.json').write_text(json.dumps(full))
    return dict(hit=True)
   if y&(y-1):continue
   nxt=(state^y)|(1<<j);cnt+=1
   if nxt not in seen:
    seen.add(nxt);todo.append(nxt)
  degree[cnt]+=1;nedge+=cnt
  if len(seen)>500000:break
 return dict(mobile=sorted(changed),inside=inside,outside=len(edge),distance=hist,degree=degree,directed_edges=nedge,states=len(seen),exhaustive=not bool(todo))
res=[]
while True:
 row=search();res.append(row);print({k:v for k,v in row.items() if k not in ['inside','mobile']},flush=True)
 if 'enlarge' not in row:break
 changed.update(row['enlarge'])
Path('plateau.json').write_text(json.dumps(res,indent=1)+'\n')
