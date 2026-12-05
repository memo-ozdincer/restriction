from run import *
from scipy.optimize import minimize
from scipy.special import expit
def bank(U,c,seed,K=3,L=128):
 r=random.Random(seed);t=time.perf_counter();b=pools(U,c);cset=set(c);ext=[(w,m) for w,m in b if m.bit_count()<=K and w not in cset]
 groups={}
 for w,m in b:
  if m.bit_count()<=K:groups.setdefault(m,[]).append((w,m))
 def subs(m):
  q=m
  while q:yield q;q=(q-1)&m
 def pad(m):
  for i in r.sample([i for i in range(len(c)) if not m>>i&1],K-m.bit_count()):m|=1<<i
  return m
 ms=[];seen=set();draws=0
 while len(ms)<L and draws<10000:
  draws+=1;arm=r.randrange(3)
  if arm==0:m=pad(0)
  elif arm==1:m=pad(r.choice(ext)[1])
  else:
   a,ma=r.choice(ext);z,mz=r.choice(ext);union=ma|mz
   if union.bit_count()>K or (a&z).bit_count()>1:continue
   m=pad(union)
  if m not in seen:seen.add(m);ms.append(m)
 pre=time.perf_counter()-t
 xs=[];pools_=[];pair_scores=[]
 # separate feature extraction per policy via operation count accounting
 ft0=time.perf_counter()
 for m in ms:
  pool=[(w,q) for q in subs(m) for w,q in groups.get(q,())]
  new=[(w,q) for w,q in pool if w not in cset]
  ps=sum((w&v).bit_count()<=1 for (w,a),(v,b) in it.combinations(new,2));pair_scores.append(ps)
  deg=[sum((w&v).bit_count()<=1 for v,q in new if w!=v) for w,q in new]
  ids=[i for i in range(len(c)) if m>>i&1]
  xs.append([len(new),ps,len([q for w,q in new if q.bit_count()==1]),len([q for w,q in new if q.bit_count()==2]),len([q for w,q in new if q.bit_count()==3]),max(deg,default=0),sum(deg)/(len(deg) or 1),sum((c[i]&c[j]).bit_count() for i,j in it.combinations(ids,2))])
  pools_.append([w for w,q in pool])
 ft=time.perf_counter()-ft0
 return ms,pools_,np.asarray(xs,float),np.asarray(pair_scores),pre,ft,draws
def roots(n,offset,nr):
 U=triples(n);ref=known(n);assert valid(ref) and len(ref)==n*(n-1)//6
 count=0
 for s in range(offset,offset+nr*8):
  c,_=make_root(U,random.Random(20261205+n*10000+s))
  if len(c)==len(ref):continue
  yield U,c,s+n*10000;count+=1
  if count>=nr:break
def main():
 train=[];target=[];t=time.perf_counter()
 for n in (13,15):
  for U,c,s in roots(n,7000,24):
   ms,pool,x,ps,prep,ft,draws=bank(U,c,s)
   y=[finish(p,3)[0] is not None for p in pool]
   train.extend(x.tolist());target+=y
 train=np.asarray(train);y=np.asarray(target,dtype=float);mu=train.mean(0);sd=train.std(0);sd[sd<1e-9]=1;X=np.column_stack((np.ones(len(train)),(train-mu)/sd))
 def fun(w):
  z=X@w;p=expit(z);val=(np.logaddexp(0,z)-y*z).mean()+.001*(w[1:]@w[1:]);g=X.T@(p-y)/len(y);g[1:]+=.002*w[1:];return val,g
 fit=minimize(fun,np.zeros(X.shape[1]),jac=True,method='L-BFGS-B',options={'maxiter':100})
 report=dict(train_count=len(y),train_positive=int(y.sum()),weight=fit.x.tolist(),mean=mu.tolist(),scale=sd.tolist(),train_seconds=time.perf_counter()-t,test={})
 for n in (19,25):
  records=[]
  for U,c,s in roots(n,9000,24):
   ms,pool,x,ps,prep,ft,draws=bank(U,c,s);pred=np.column_stack((np.ones(len(x)),(x-mu)/sd))@fit.x
   orders=dict(random=list(range(len(ms))),availability=sorted(range(len(ms)),key=lambda i:-x[i,0]),pair=sorted(range(len(ms)),key=lambda i:(-ps[i],-x[i,0])),learned=sorted(range(len(ms)),key=lambda i:-pred[i]))
   res={}
   for m,ord in orders.items():
    t=time.perf_counter();attempts=[];end=None;nodes=0
    for i in ord[:64]:
     got,nn=finish(pool[i],3);nodes+=nn;attempts.append([int(ms[i]),nn,got is not None])
     if got:
      end=[w for j,w in enumerate(c) if not ms[i]>>j&1]+got;assert valid(end) and len(end)==len(c)+1;break
    res[m]=dict(witness=end,attempts=attempts,nodes=nodes,seconds=time.perf_counter()-t+prep+(ft if m!='random' else 0))
   records.append(dict(root=c,seed=s,arms=res,bank_size=len(ms),draws=draws));print(n,s,{m:(len(v['attempts']) if v['witness'] else None) for m,v in res.items()},flush=True)
  report['test'][str(n)]=records;(P/'learned.json').write_text(json.dumps(report))
if __name__=='__main__':main()
