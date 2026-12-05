import sys,time,gzip,json,random,hashlib,subprocess,os
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;E=P.parent
sys.path.insert(0,str(E/'paper1_shared_evidence_20261205'))
from run import verify
class Finish:
 def __init__(self):
  exe=P/'compiler';subprocess.run(['c++','-O3','-std=c++17','-DLOCAL_WIDTH=5',str(E/'consequence_circuit/windows.cpp'),'-o',str(exe)],check=True)
  self.p=subprocess.Popen([str(exe),'--retime-server'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True);assert self.p.stdout.readline().strip()=='READY'
 def chunk(self,s,n):
  if not s:return []
  w=sorted({x for g in s for x in divmod(g,n)});mp={v:i for i,v in enumerate(w)};c=[8*mp[g//n]+mp[g%n] for g in s]
  self.p.stdin.write(' '.join(map(str,[8,1,len(c),*c]))+'\n');self.p.stdin.flush()
  o=json.loads(self.p.stdout.readline())['seq']
  if any(a//8>=len(w) or a%8>=len(w) for a in o):return list(s)
  return [n*w[a//8]+w[a%8] for a in o]
 def sweep(self,s,n):
  out=[];cur=[];used=set()
  for a in s:
   z=set(divmod(a,n))
   if len(z|used)>8:out.extend(self.chunk(cur,n));cur=[];used=set()
   cur.append(a);used|=z
  return out+self.chunk(cur,n)
 def compile(self,s,n,seed=1):
  if n==8:
   self.p.stdin.write(' '.join(map(str,[8,seed,len(s),*s]))+'\n');self.p.stdin.flush()
   return json.loads(self.p.stdout.readline())['seq']
  while True:
   m=len(s);s=self.sweep(s,n);s=self.sweep(s[::-1],n)[::-1];assert len(s)<=m
   if len(s)==m:return s
def sem(s,n):
 r=[1<<i for i in range(n)]
 for a in s:c,t=divmod(a,n);r[t]^=r[c]
 return r
def mutate(s,n,rng):
 # Identity insertions, locally verified two-to-three edge exchange, commuting permutations.
 for _ in range(25):
  if len(s)<2:break
  pos=rng.randrange(len(s)-1);a,b=s[pos:pos+2];c,t=divmod(a,n);u,v=divmod(b,n);mode=rng.randrange(4)
  old=[a,b];new=None
  if mode==0 and t!=u and v!=c:new=[b,a]
  elif mode==1 and len({c,t,u,v})==3 and (t==u or v==c):
   g=c*n+v if t==u else u*n+t
   for z in ([b,a,g],[g,b,a],[b,g,a]):
    if sem(old,n)==sem(z,n):new=z;break
  elif mode==2:
   # insert canceling pair around a commuting interval of length 1–4
   end=min(len(s),pos+1+rng.randrange(4));old=s[pos:end];q=rng.randrange(n);w=rng.randrange(n-1);w+=w>=q;g=q*n+w
   if all(x%n!=q and x//n!=w for x in old):new=[g]+old+[g]
  elif mode==3 and a==b:new=[]
  if new is None or old==new:continue
  assert sem(old,n)==sem(new,n)
  out=s[:pos]+new+s[pos+len(old):];assert len(out)<=max(20,3*len(s))
  left=s[max(0,pos-4):pos];right=s[pos+len(old):pos+len(old)+4]
  wset=lambda z:{x for g in z for x in divmod(g,n)}
  f=np.array([1,*[int(mode==i) for i in range(4)],(len(new)-len(old)),pos/max(len(s),1),len(wset(left+new+right)),len(wset(new)&wset(left)),len(wset(new)&wset(right)),len(s)/n, len(old),len(new)],float)
  return out,f,mode,pos
 return list(s),np.zeros(13),-1,0
def main():
 src=E/'paper1_compiler_parity_20261203/pyzx_default_compiled.json.gz';data=json.load(gzip.open(src,'rt'));co=Finish();fit=[];ys=[];train=[];test=[]
 def get(r,i):
  x=r['root']['matrix'];n=len(x);frames=sorted(enumerate(r['frames']),key=lambda f:len(f[1]['best']['seq']));idx,start=min(frames[:8],key=lambda f:len(f[1]['compiled']));return x,n,frames,list(start['best']['seq']),list(start['compiled']),41817+50*i+idx
 for i,r in enumerate(data['panels'][0]['rows'][:60]):
  x,n,frames,s,base,seed=get(r,i);rng=random.Random(911000+i);assert co.compile(s,n,seed)==base;verify(x,base)
  for z in range(48):
   m,f,a,p=mutate(s,n,rng);verify(x,m);o=co.compile(m,n,seed);verify(x,o);fit.append(f);ys.append(len(base)-len(o));train.append([i,a,p,len(s),len(m),len(base),len(o)])
 X=np.array(fit);y=np.array(ys);w=np.linalg.solve(X.T@X+np.eye(X.shape[1])*3,X.T@y)
 print('train',len(y),'improvement',int((y>0).sum()),'coeff',w.tolist(),flush=True)
 for panel in data['panels']:
  rows=panel['rows'][60:] if panel==data['panels'][0] else panel['rows'][:20]
  for i,r in enumerate(rows):
   orig_i=i+60 if panel==data['panels'][0] else i; x,n,frames,s,base,seed=get(r,orig_i);verify(x,base);assert co.compile(s,n,seed)==base;res={};bs=len(base)
   for mode in ('random','raw','learned'):
    rng=random.Random(912000+i+n*100);cur=list(s);best=list(base);trace=[];ts=time.perf_counter()
    for step in range(32):
     proposals=[mutate(cur,n,rng) for _ in range(12)]
     if mode=='random':q=proposals[0]
     elif mode=='raw':q=min(proposals,key=lambda z:len(z[0]))
     else:q=max(proposals,key=lambda z:float(w@z[1]))
     m,f,a,p=q;verify(x,m);o=co.compile(m,n,seed);verify(x,o)
     if len(o)<=len(best):cur=m;best=o
     trace.append([a,p,len(m),len(o),len(best)])
    res[mode]=dict(score=len(best),seq=best,wall=time.perf_counter()-ts,trace=trace)
   ts=time.perf_counter();best=base
   for idx,f in frames[8:40]:
    o=co.compile(f['best']['seq'],n,41817+50*orig_i+idx);verify(x,o);assert len(o)==len(f['compiled'])
    if len(o)<len(best):best=o
   res['classical_frames']=dict(score=len(best),seq=best,wall=time.perf_counter()-ts)
   test.append(dict(panel=panel['name'],id=r['root']['id'],width=n,base=bs,methods=res))
   print(panel['name'],i,bs,{m:z['score'] for m,z in res.items()},flush=True)
   with gzip.open(P/'results.json.gz','wt') as f:json.dump(dict(train=train,coeff=w.tolist(),test=test,source_sha=hashlib.sha256(src.read_bytes()).hexdigest()),f,separators=(',',':'))
 co.p.stdin.close();assert co.p.wait()==0
if __name__=='__main__':main()
