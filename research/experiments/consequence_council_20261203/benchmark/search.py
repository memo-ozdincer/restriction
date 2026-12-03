import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['MKL_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1';os.environ['VECLIB_MAXIMUM_THREADS']='1'
import numpy as np
import itertools,sys,json,gzip,time,heapq,collections,argparse,subprocess
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
P=Path(__file__).resolve().parent
A=list(itertools.permutations(range(8),2));AI={a:i for i,a in enumerate(A)}
I=sum(1<<(9*i) for i in range(8))
W=None
def move(s,a):
 i,j=A[a];return s^(((s>>(8*i))&255)<<(8*j))
def pack(m):
 return sum(int(m[i][j])<<(8*i+j) for i in range(8) for j in range(8))
def unpack(s):
 return ((np.uint64(s)>>np.arange(64,dtype=np.uint64))&1).astype(np.uint8).reshape(8,8)
def statepath(s,p):
 o=[s]
 for a in p:s=move(s,a);o.append(s)
 return o
def verify(s,p):
 # basis column independent scalar replay
 m=unpack(s);x=[sum(int(m[i,j])<<i for i in range(8)) for j in range(8)]
 for a in p:
  i,j=A[a];x=[v^(((v>>i)&1)<<j) for v in x]
 assert x==[1<<i for i in range(8)]
 assert statepath(s,p)[-1]==I
def invert(m):
 x=m.copy();v=np.eye(8,dtype=np.uint8)
 for c in range(8):
  j=c+np.flatnonzero(x[c:,c])[0];x[[c,j]]=x[[j,c]];v[[c,j]]=v[[j,c]]
  for i in np.flatnonzero(x[:,c]):
   if i!=c:x[i]^=x[c];v[i]^=v[c]
 assert np.array_equal(x,np.eye(8,dtype=np.uint8));return v
def frame(m,k,p):
 x=m if k==0 else invert(m) if k==1 else m.T if k==2 else invert(m).T
 q=np.argsort(p);return pack(x[np.ix_(q,q)])
def back(a,k,p):
 q=np.argsort(p);b=[(int(q[A[x][0]]),int(q[A[x][1]])) for x in a]
 if k in (1,2):b=b[::-1]
 if k in (2,3):b=[(j,i) for i,j in b]
 return [AI[z] for z in b]
def init(weight):
 global W
 with np.load(weight) as z:W={k:z[k] for k in z.files}
def fwd(ss):
 x=((np.asarray(ss,np.uint64)[:,None]>>np.arange(64,dtype=np.uint64))&1).astype('f')
 def lin(x,k):
  q='linear' if k==0 else 'linear_'+str(k);return x@W[q+'/w']+W[q+'/b']
 def elu(x):
  z=x.copy();m=z<0;z[m]=np.expm1(z[m]);return z
 for k in (0,3,6):
  s=lin(x,k);x=elu(s);x=elu(lin(x,k+1));x=elu(lin(x,k+2)+s)
 return lin(x,9).argmax(1).tolist()
def roll(roots,caps,cache,limit):
 B=len(roots);cur=roots[:];seq=[[] for s in roots];seen=[set() for s in roots];status=['active']*B;calls=unique=0
 for tick in range(max(caps,default=0)+1):
  ids=[]
  for j,s in enumerate(cur):
   if status[j]!='active':continue
   if s==I:status[j]='solved'
   elif tick>=caps[j]:status[j]='bound'
   elif s in seen[j]:status[j]='cycle'
   else:seen[j].add(s);ids.append(j)
  if not ids:break
  remaining=limit-calls
  if len(ids)>remaining:
   for j in ids[remaining:]:status[j]='budget'
   ids=ids[:remaining]
  if not ids:break
  calls+=len(ids);missing=list(dict.fromkeys(cur[j] for j in ids if cur[j] not in cache));unique+=len(missing)
  for k in range(0,len(missing),512):
   z=missing[k:k+512];cache.update(zip(z,fwd(z)))
  for j in ids:a=cache[cur[j]];seq[j].append(a);cur[j]=move(cur[j],a)
 return seq,status,calls,unique
def lb(s):
 # number of wrong rows and columns, admissible as each gate changes one row;
 # inverse/transpose path has equal length
 x=s^I;r=sum((x>>(8*i))&255!=0 for i in range(8));c=(x|(x>>8)|(x>>16)|(x>>24)|(x>>32)|(x>>40)|(x>>48)|(x>>56))&255
 return max(r,c.bit_count())
def closure(s,inc,budget):
 start=time.monotonic();best=inc[:];cache={};calls=unique=0;queue=[(len(inc),tuple(inc))];seen={tuple(inc)};proposals=0;records=[];wave=0
 # same partial prefix and resulting state need not be evaluated twice at same depth/cap.
 # Greedy completion is deterministic; skip duplicate candidate with no shorter prefix.
 checked={}
 while queue and calls<budget:
  _,p=heapq.heappop(queue);p=list(p);path=statepath(s,p);assert path[-1]==I
  roots=[];caps=[];pref=[]
  for j,ss in enumerate(path[:-1]):
   for a in range(56):
    if a==p[j] or (j and a==p[j-1]):continue
    nxt=move(ss,a);depth=j+1;cap=len(best)-depth
    if lb(nxt)>cap:continue
    # previous candidate with shorter prefix had at least as much remaining allowance
    if checked.get(nxt,10**9)<=depth:continue
    checked[nxt]=depth;roots.append(nxt);caps.append(cap);pref.append((j,a))
  seq,status,nn,un=roll(roots,caps,cache,budget-calls);calls+=nn;unique+=un;wave+=1;proposals+=len(roots);wins=[]
  for (j,a),tail,st,nxt,cap in zip(pref,seq,status,roots,caps):
   row=dict(prefix=j,gate=a,start=nxt,cap=cap,tail=tail,status=st)
   if st=='solved':
    cand=p[:j]+[a]+tail;verify(s,cand)
    if tuple(cand) not in seen:
     seen.add(tuple(cand));heapq.heappush(queue,(len(cand),tuple(cand)))
    if len(cand)<len(best):best=cand;wins.append(dict(prefix=j,gate=a,candidate=cand))
    row['total']=len(cand)
   records.append(row)
  records.append(dict(wave=wave,expanded=p,improvements=wins,best=len(best),calls=calls,unique=unique))
  if not roots and not queue:break
 return dict(best=best,calls=calls,unique=unique,proposals=proposals,waves=wave,seconds=time.monotonic()-start,raw=records)
def portfolio(s,inc,budget,seed):
 start=time.monotonic();best=inc[:];cache={};calls=unique=0;records=[];rng=np.random.default_rng(seed);m=unpack(s);seen=set()
 while calls<budget:
  coords=[]
  while len(coords)<128:
   k=int(rng.integers(4));p=tuple(rng.permutation(8).tolist())
   if (k,p) in seen:continue
   seen.add((k,p));coords.append((k,p))
  roots=[frame(m,k,p) for k,p in coords]
  seq,status,nn,un=roll(roots,[len(best)]*len(roots),cache,budget-calls);calls+=nn;unique+=un
  for (k,p),tail,st in zip(coords,seq,status):
   row=dict(k=k,p=p,tail=tail,status=st)
   if st=='solved':
    cand=back(tail,k,p);verify(s,cand);row['total']=len(cand)
    if len(cand)<len(best):best=cand
   records.append(row)
  if nn==0:break
 return dict(best=best,calls=calls,unique=unique,proposals=len(records),seconds=time.monotonic()-start,raw=records)
def astar(s,inc,budget):
 start=time.monotonic();res=subprocess.run([str(P/'exact_search'),str(s),str(len(inc)),str(budget)],capture_output=True,text=True,check=True);out=json.loads(res.stdout)
 best=inc
 for q in out:
  if q['candidate'] is not None:verify(s,q['candidate']);best=min(best,q['candidate'],key=len)
 return dict(best=best,seconds=time.monotonic()-start,arms=out)
def run(row):
 t=time.monotonic();s=pack(row['root']);inc=row['incumbent'];verify(s,inc)
 cl=closure(s,inc,20000);port=portfolio(s,inc,20000,120603000+row['id']);ast=astar(s,inc,200000)
 for z in (cl,port,ast):verify(s,z['best'])
 out=dict(id=row['id'],root=row['root'],incumbent=inc,source=row['source'],closure=cl,portfolio=port,astar=ast,seconds=time.monotonic()-t)
 q=P/'runs';q.mkdir(exist_ok=True)
 with gzip.GzipFile(q/f'{row["id"]:03}.json.gz','wb',mtime=0) as f:f.write(json.dumps(out,separators=(',',':')).encode())
 print(row['id'],len(inc),len(cl['best']),len(port['best']),len(ast['best']),round(out['seconds'],3),flush=True)
 return {k:len(z['best']) for k,z in [('closure',cl),('portfolio',port),('astar',ast)]}|dict(id=row['id'],incumbent=len(inc),closure_calls=cl['calls'],portfolio_calls=port['calls'],closure_unique=cl['unique'],portfolio_unique=port['unique'],closure_sec=cl['seconds'],portfolio_sec=port['seconds'],astar_sec=ast['seconds'])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--workers',type=int,default=1);p.add_argument('--weight',type=Path,default=P/'weights.npz');p.add_argument('--smoke',action='store_true');a=p.parse_args()
 rows=json.load(open(P/'search_inputs.json'))['rows'];rows=rows[:1] if a.smoke else rows
 t=time.monotonic()
 if a.workers==1:init(a.weight);results=[run(z) for z in rows]
 else:
  with ProcessPoolExecutor(a.workers,initializer=init,initargs=(a.weight,)) as e:results=list(e.map(run,rows))
 (P/('smoke_summary.json' if a.smoke else 'search_summary.json')).write_text(json.dumps(dict(results=results,seconds=time.monotonic()-t),indent=2))
