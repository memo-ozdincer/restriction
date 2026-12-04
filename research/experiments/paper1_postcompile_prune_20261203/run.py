import sys,os,time,gzip,json,hashlib,subprocess
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
E=P.parent
sys.path.insert(0,str(E/'selection_applications'))
import importlib.util
spec=importlib.util.spec_from_file_location("archived_selection_app",E/"selection_applications/run.py")
parent=importlib.util.module_from_spec(spec);spec.loader.exec_module(parent)
def missing_control(m):
 basis=[1<<i for i in range(8)]
 def direction(x):
  rows=np.packbits(x,axis=1,bitorder="little").flatten().tolist()
  ds=[a^b for a,b in zip(rows,basis) if a!=b]
  return len(ds)+(len(set(ds)-set(rows)-set(basis))+1)//2
 return max(direction(m),direction(m.T))
def verify(x,seq): parent.prior.check(x,seq,len(x))
def encode(seq,n):return [c*n+t for c,t in seq]
def decode(seq,n):return [divmod(int(a),n) for a in seq]
def unframe(seq,k,p,n):return encode(parent.prior.back(seq,k,p),n)
# parent.prior.back takes q=argsort(p) and reverses/transposes for respective mode.
# Its inverse is the same sign/orientation with inverse permutation.
def recover(seq,k,p,n):return parent.prior.back(decode(seq,n),k,np.argsort(p))
def segments(x,k,p,raw):
 n=len(x);ori=parent.alpha.orient(x,k,p);l,m,r,active=parent.dynamic(ori);rd=recover(raw,k,p,n)
 assert rd[:len(l)]==l
 if r:assert rd[-len(r):]==r
 mid=rd[len(l):len(rd)-len(r) if r else len(rd)]
 assert all(a in active and b in active for a,b in mid)
 local=encode([(active.index(a),active.index(b)) for a,b in mid],8)
 verify(m,local)
 assert unframe(l+mid+r,k,p,n)==raw
 return l,m,r,active,local
def finish(compiler,x,k,p,parts,opt_outer=False,known=None):
 l,m,r,active,local=parts;n=len(x)
 if known is None:known=(encode(l,n),encode(r,n))
 t=time.perf_counter()
 inner=compiler.compile(local,8);verify(m,inner)
 mapped=[active[a]*n+active[b] for a,b in decode(inner,8)]
 seq=unframe(decode(known[0]+mapped+known[1],n),k,p,n);verify(x,seq)
 return seq,time.perf_counter()-t

def lazy(scores,lbs,calls,top=8,batch=1):
 order=sorted(range(len(scores)),key=lambda i:(lbs[i],i));touched=[];rank=[]
 for i in range(0,len(order),batch):
  if len(rank)>=top and (lbs[order[i]],order[i])>=rank[top-1]:break
  for j in order[i:i+batch]:
   touched.append(j)
   if scores[j] is not None:rank.append((scores[j],j))
  rank.sort()
 return dict(ids=[j for _,j in rank[:top]],touched=touched,calls=sum(calls[i] for i in touched))
def roots():
 a=json.load(gzip.open(E/'selection_applications/dynamic.json.gz','rt'))
 b=json.load(gzip.open(E/'selection_applications/dynamic-64.json.gz','rt'))
 return [r for n in (16,32) for r in [r for r in a if r['n']==n and r['kind']=='published'][:6]]+b
def main():
 co=parent.prior.Compiler();records=[]
 for root in roots():
  t=time.perf_counter();x=np.array(root['x'],np.uint8);n=len(x);frames=parent.framebank(n);cands=root['arms']['alpha']['candidates']
  lbs=[[],[]];scores=[[],[]];sols=[[],[]];full=[];calls=[];fulls=[];timeprep=0.;timefull=0.;times=[[],[]];outer_calls=0
  for j,(k,p) in enumerate(frames):
   c=cands[j];calls.append(c['calls']);ori=parent.alpha.orient(x,k,p);l,m,r,active=parent.dynamic(ori)
   rawouter=(encode(l,n),encode(r,n));q=time.perf_counter()
   optouter=tuple(co.compile(s,n) for s in rawouter);outer_calls+=2;timeprep+=time.perf_counter()-q
   for a,outer in enumerate((rawouter,optouter)):lbs[a].append(sum(map(len,outer))+missing_control(m))
   if 'raw' not in c:
    full.append(None);fulls.append(None)
    for a in (0,1):scores[a].append(None);sols[a].append(None);times[a].append(0.)
    continue
   raw=c['raw'];verify(x,raw);parts=segments(x,k,p,raw)
   q=time.perf_counter();un=co.compile(raw,n);timefull+=time.perf_counter()-q;verify(x,un);full.append(len(un));fulls.append(un)
   for a,outer in enumerate((rawouter,optouter)):
    s,dt=finish(co,x,k,p,parts,known=outer);assert lbs[a][-1]<=len(s)
    scores[a].append(len(s));sols[a].append(s);times[a].append(dt)
  opts=[]
  for a in range(2):
   desired=[j for _,j in sorted((z,j) for j,z in enumerate(scores[a]) if z is not None)[:8]]
   picks=[lazy(scores[a],lbs[a],calls,batch=b) for b in (1,4)]
   assert all(p['ids']==desired for p in picks)
   opts.append(dict(lbs=lbs[a],scores=scores[a],sequences=sols[a],times=times[a],full_ids=desired,lazy=picks))
  row=dict(name=root['name'],width=n,x=root['x'],calls=calls,full_scores=full,full_sequences=fulls,arms=opts,known_outer_seconds=timeprep,outer_calls=outer_calls,full_compile_seconds=timefull,wall=time.perf_counter()-t)
  records.append(row)
  print(root['name'],n,'full',min(z for z in full if z is not None),'fixed/optimized',[(min(z for z in s if z is not None),p['lazy'][0]['calls'],p['lazy'][1]['calls']) for s,p in zip(scores,opts)],'calls',sum(calls),'wall',round(row['wall'],2),flush=True)
  with gzip.GzipFile(P/'archive.json.gz','wb',mtime=0) as f:f.write(json.dumps(records,separators=(',',':')).encode())
 co.proc.stdin.close();assert co.proc.wait()==0
if __name__=='__main__':main()
