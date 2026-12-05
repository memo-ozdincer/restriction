"""Independent Dijkstra checker, using token-order instead of position-order arrays."""
import itertools as it,heapq,json,collections,gzip,math
from pathlib import Path
from fractions import Fraction
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'consequence_routing'

def solve_pattern(sub,mask,g):
  p=list(it.combinations(sub,2)); tariff={q:int(mask>>i&1) for i,q in enumerate(p)}
  perms=list(it.permutations(sub)); ids={p:i for i,p in enumerate(perms)}
  edges=[]
  for line in perms:
    row=[]
    for j in range(len(sub)-1):
      nxt=list(line);nxt[j],nxt[j+1]=nxt[j+1],nxt[j]
      row.append((ids[tuple(nxt)],tariff[tuple(sorted(line[j:j+2]))]))
    edges.append(row)
  v=[0]*len(perms)
  for a,b in reversed(g):
    if a not in sub or b not in sub:continue
    d=[v[i] if abs(line.index(a)-line.index(b))==1 else 10**9 for i,line in enumerate(perms)]
    q=[(x,i) for i,x in enumerate(d) if x<10**9];heapq.heapify(q)
    while q:
      x,i=heapq.heappop(q)
      if x!=d[i]:continue
      for j,c in edges[i]:
        y=x+c
        if y<d[j]:d[j]=y;heapq.heappush(q,(y,j))
    v=d
  return v[0]
def check_obj(obj,g):
  used=collections.Counter();value=Fraction(0)
  for c in obj['active']:
    sub=tuple(c['subset']);mask=c['mask']
    pairs=list(it.combinations(sub,2))
    cost=solve_pattern(sub,mask,g)
    assert cost==c['value'],(c,cost)
    w=Fraction(c['weight'],c['den'])
    assert w>0
    for i,p in enumerate(pairs):
      if mask>>i&1:used[p]+=w
    value+=w*cost
  assert max(used.values(),default=0)<=1
  assert value==Fraction(obj['rational'])
  assert math.ceil(value)==obj['lower']
  return dict(checked=len(obj['active']),rational=str(value),lower=math.ceil(value),max_pair_charge=str(max(used.values(),default=0)))
def check_route(n,g,path,opt):
  line=list(range(n));i=0
  for s in [*path,None]:
    while i<len(g) and abs(line.index(g[i][0])-line.index(g[i][1]))==1:i+=1
    if s is not None:
      assert 0<=s<n-1
      line[s],line[s+1]=line[s+1],line[s]
  assert i==len(g) and len(path)==opt

def main():
  rows=json.load(gzip.open(OLD/'meeting.json.gz'));scale=json.load(open(OLD/'scale.json'))
  sources={r['name']:r['interactions'] for r in rows if 'sabre' in r}
  sources.update({r['name']:r['interactions'] for r in scale['circuits']})
  res={}
  for row in json.load(open(HERE/'results.json')):
    name=row['name'];g=sources[name]
    res[name]={k:check_obj(row[k],g) for k in ['uniform','weighted']}
    for k in ['astar_uniform','astar_weighted']:
      if k not in row:continue
      path=list(map(int,row[k]['path'].split()))
      if not path:
        old=next(x for x in rows if x['name']==name)
        path=[i for i in old['h4']['events'] if i!='gate']
      check_route(row['n'],g,path,row[k]['best'])
  if (HERE/'wider.json').exists():
    for i,row in enumerate(json.load(open(HERE/'wider.json'))):
      res['wide'+str(i)]=check_obj(row['solution'],sources['adder_n28'])
  (HERE/'check.json').write_text(json.dumps(res,indent=2)+'\n')
  print(res)
if __name__=='__main__':main()
