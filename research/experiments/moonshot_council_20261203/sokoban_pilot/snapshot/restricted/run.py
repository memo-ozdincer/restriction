import sys,json,itertools,collections,concurrent.futures as cf,time
from pathlib import Path
ROOT=Path(__file__).parent;BASE=ROOT.parents[1];sys.path.insert(0,str(BASE))
from prepare import canonical,dirs
from run import replay,map_moves
f,b,g,p=canonical((ROOT/'snapshot.xsb').read_text().splitlines())
cells=sorted(f);idx={v:i for i,v in enumerate(cells)}
N=len(cells);adj=[[idx.get((x+dx,y+dy),-1) for dx,dy in dirs] for x,y in cells]
A=[sum(1<<j for j in a if j>=0) for a in adj];B=sum(1<<idx[v] for v in b);G=sum(1<<idx[v] for v in g);P=idx[p];placed=[idx[v] for v in sorted(b&g)];assert len(placed)==25 and len(b)==27
def bits(m):
 while m:
  z=m&-m;yield z.bit_length()-1;m-=z
def reach(start,ob):
 seen=1<<start;front=seen
 while front:
  n=0
  for z in bits(front):n|=A[z]
  front=n&~(seen|ob);seen|=front
 return seen
def walk(start,end,blocked):
 q=[start];par={start:None}
 for z in q:
  if z==end:break
  for k,nb in enumerate(adj[z]):
   if nb>=0 and not ((blocked>>nb)&1) and nb not in par:par[nb]=(z,k);q.append(nb)
 assert end in par
 ans=[];z=end
 while par[z] is not None:z,k=par[z];ans.append('urdl'[k])
 return ''.join(reversed(ans))
def solve(sub):
 st=time.monotonic();fixed=sum(1<<v for v in placed if v not in sub);active=B^fixed;goal=G^fixed
 r=reach(P,B);start=(active,(r&-r).bit_length()-1);q=[start];par={start:None};sol=None;cap=100000
 for s in q:
  boxes,pl=s
  if boxes==goal:sol=s;break
  if len(par)>=cap:break
  occ=boxes|fixed;r=reach(pl,occ)
  for z in bits(boxes):
   for k,nb in enumerate(adj[z]):
    behind=adj[z][(k+2)%4]
    if nb<0 or behind<0 or ((occ>>nb)&1) or not ((r>>behind)&1):continue
    new=boxes^(1<<z)^(1<<nb);rr=reach(z,new|fixed);n=(new,(rr&-rr).bit_length()-1)
    if n not in par:par[n]=(s,z,k);q.append(n)
 res=dict(sub=[cells[v] for v in sub],states=len(par),solved=sol is not None,exhausted=sol is None and len(par)<cap,seconds=time.monotonic()-st)
 if sol:
  path=[];s=sol
  while par[s] is not None:old,z,k=par[s];path.append((z,k));s=old
  cur=P;occ=B;answer=''
  for z,k in reversed(path):
   behind=adj[z][(k+2)%4];answer+=walk(cur,behind,occ)+'URDL'[k];nb=adj[z][k];occ^=(1<<z)|(1<<nb);cur=z
  ok,push,trace=replay((ROOT/'snapshot.xsb').read_text().splitlines(),answer);assert ok
  full=map_moves((ROOT/'prefix.txt').read_text().strip()+answer,1);ok,push,trace=replay((BASE/'boards/641/original.xsb').read_text().splitlines(),full);assert ok
  res.update(suffix=answer,original_solution=full,pushes=push)
 return res
if __name__=='__main__':
 records=[]
 for k in (0,1,2):
  jobs=list(itertools.combinations(placed,k))
  with cf.ProcessPoolExecutor(max_workers=8) as ex:
   rr=list(ex.map(solve,jobs))
  records+=rr;(ROOT/'results.json').write_text(json.dumps(records,indent=2))
  print(k,len(rr),sum(v['solved'] for v in rr),sum(v['exhausted'] for v in rr),sum(v['states'] for v in rr),flush=True)
  if any(v['solved'] for v in rr):break
