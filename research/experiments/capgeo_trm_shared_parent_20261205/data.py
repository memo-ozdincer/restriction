import random, csv, json, argparse, hashlib, time
from pathlib import Path

def solve(board,n,br,bc,cap=2,randomizer=None):
 g=list(board);full=(1<<n)-1;bmask=[0]*n;rmask=[0]*n;cmask=[0]*n
 block=lambda i:(i//n//br)*(n//bc)+(i%n//bc)
 for i,v in enumerate(g):
  if not v:continue
  vbit=1<<(v-1);r=i//n;c=i%n;b=block(i)
  if (rmask[r]|cmask[c]|bmask[b])&vbit:return [],0
  rmask[r]|=vbit;cmask[c]|=vbit;bmask[b]|=vbit
 results=[];calls=0
 def dfs():
  nonlocal calls
  calls+=1;best=-1;mask=0;cnt=n+1
  for i,v in enumerate(g):
   if v:continue
   mm=full&~(rmask[i//n]|cmask[i%n]|bmask[block(i)]);nn=mm.bit_count()
   if nn<cnt:best=i;mask=mm;cnt=nn
   if cnt<=1:break
  if best<0:
   results.append(g.copy());return
  if not mask:return
  r=best//n;c=best%n;b=block(best)
  vs=[v for v in range(1,n+1) if mask&(1<<(v-1))]
  if randomizer:randomizer.shuffle(vs)
  for v in vs:
   bit=1<<(v-1);g[best]=v;rmask[r]|=bit;cmask[c]|=bit;bmask[b]|=bit
   dfs()
   g[best]=0;rmask[r]^=bit;cmask[c]^=bit;bmask[b]^=bit
   if len(results)>=cap:return
 dfs();return results,calls

def valid(board,clues,n,br,bc):
 target=set(range(1,n+1))
 if any(c and c!=v for c,v in zip(clues,board)):return False
 return all(set(board[r*n:(r+1)*n])==target for r in range(n)) and all(set(board[c::n])==target for c in range(n)) and all(set(board[(r+dr)*n+c+dc] for dr in range(br) for dc in range(bc))==target for r in range(0,n,br) for c in range(0,n,bc))

def singles(clues,n,br,bc):
 g=list(clues);groups=[[r*n+c for c in range(n)] for r in range(n)]+[[r*n+c for r in range(n)] for c in range(n)]+[[ (r+dr)*n+c+dc for dr in range(br) for dc in range(bc)] for r in range(0,n,br) for c in range(0,n,bc)]
 containing=[[grp for grp in groups if i in grp] for i in range(n*n)];allvals=set(range(1,n+1));rounds=0
 while True:
  cand={i:allvals-{g[j] for grp in containing[i] for j in grp if g[j]} for i,v in enumerate(g) if not v}
  if not cand:return g,rounds
  if any(not cs for cs in cand.values()):return g,rounds
  move=next(((i,next(iter(cs))) for i,cs in cand.items() if len(cs)==1),None)
  if move is None:
   for grp in groups:
    for v in sorted(allvals-{g[i] for i in grp}):
     ii=[i for i in grp if i in cand and v in cand[i]]
     if len(ii)==1:move=(ii[0],v);break
    if move:break
  if move is None:return g,rounds
  g[move[0]]=move[1];rounds+=1

def sample_bank(rng,n,br,bc,k,blanks,seen):
 out=[];attempts=0
 while len(out)<k:
  attempts+=1
  solved,_=solve([0]*(n*n),n,br,bc,cap=1,randomizer=rng)
  g=solved[0];idx=list(range(n*n));rng.shuffle(idx)
  target=rng.choice(blanks);removed=0
  for i in idx:
   old=g[i];g[i]=0
   if len(solve(g,n,br,bc,2)[0])==1:removed+=1
   else:g[i]=old
   if removed==target:break
  if removed!=target or tuple(g) in seen:continue
  seen.add(tuple(g));out.append(g)
 print('generated',n,br,bc,k,blanks,attempts,flush=True);return out

def main():
 p=argparse.ArgumentParser();p.add_argument('--public',required=True);p.add_argument('--out',required=True);args=p.parse_args()
 st=time.monotonic();seen=set();data={}
 for key,n,br,bc,k,blanks,seed in [
  ('train_target',4,2,2,8192,[4,5,6,7,8],84031),
  ('train_broad',4,2,2,8192,list(range(1,9)),84032),
  ('hold4',4,2,2,128,[4,5,6,7,8],84033),
  ('hold6_count',6,2,3,128,[4,5,6,7,8],84034),
  ('hold6_frac',6,2,3,128,[9,11,13,15,18],84035),
  ('hold9_count',9,3,3,128,[4,5,6,7,8],84036),
  ('hold9_frac',9,3,3,128,[20,25,30,35,40],84037)]:
  data[key]=dict(n=n,br=br,bc=bc,boards=sample_bank(random.Random(seed),n,br,bc,k,blanks,seen))
 with open(args.public) as f:source=list(csv.DictReader(f))
 inds=list(range(len(source)));random.Random(84038).shuffle(inds);selected=[]
 for i in inds[:128]:
  r=source[i];g=[int(v) if v.isdigit() else 0 for v in r['question']];answer=list(map(int,r['answer']))
  assert valid(answer,g,9,3,3);selected.append(g)
 data['public9']=dict(n=9,br=3,bc=3,boards=selected,indices=inds[:128],ratings=[source[i]['rating'] for i in inds[:128]])
 results={}
 for key,panel in data.items():
  if key.startswith('train'):continue
  n,br,bc=panel['n'],panel['br'],panel['bc'];rec=[]
  for g in panel['boards']:
   t=time.monotonic();ans,calls=solve(g,n,br,bc,2);dt=time.monotonic()-t
   ss,rounds=singles(g,n,br,bc)
   assert len(ans)==1 and valid(ans[0],g,n,br,bc)
   rec.append(dict(singles_valid=valid(ss,g,n,br,bc),singles_rounds=rounds,search_calls=calls,seconds=dt,blanks=g.count(0)))
  results[key]=rec
 doc=dict(data=data,classical=results,generation_seconds=time.monotonic()-st,public_sha256=hashlib.sha256(Path(args.public).read_bytes()).hexdigest())
 Path(args.out).write_text(json.dumps(doc,separators=(',',':'))+'\n')
if __name__=='__main__':main()
