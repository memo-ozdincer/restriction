import itertools,json
from pathlib import Path
import numpy as np
from sample import run
def verify():
 rng=np.random.default_rng(6001);cases=0;errors=0
 for stress in (1,50,100):
  for mode in (0,1,2):
   for j in range(10):
    n=3;G=20;z=rng.normal(size=(1,n,n))*stress;u=rng.random((1,G,n));y=rng.integers(n,size=(1,n));a,m,r,l,c=run(z,u,y,mode)
    outcomes=np.array(list(itertools.product(range(n),repeat=n)))
    # Direct log weight over finite complete outputs, no trie. Stable even concentrated.
    score=z[0,np.arange(n),outcomes].sum(1);blocked=set()
    for k in range(G):
     if k%10==0:blocked.clear()
     allowed=np.array([tuple(x) not in blocked for x in outcomes]);ss=score[allowed];q=np.exp(ss-ss.max());q/=q.sum();x=outcomes[allowed];mm=np.zeros((n,n))
     for i in range(n):
      for v in range(n):mm[i,v]=q[x[:,i]==v].sum()
     assert np.allclose(mm,m[0,k],atol=1e-10,rtol=1e-10), (stress,mode,k,mm,m[0,k]);assert tuple(a[0,k]) not in blocked
     # Independently replay categorical sequence inverse-CDF with original uniforms.
     z0=x.copy();q0=q.copy()
     for i in range(n):
      ww=np.bincount(z0[:,i],weights=q0,minlength=n);ww/=ww.sum();draw=int((u[0,k,i]>ww.cumsum()).sum());assert draw==int(a[0,k,i]),(stress,mode,k,i,draw,a[0,k])
      keep=z0[:,i]==draw;z0=z0[keep];q0=q0[keep]
     # Verify exact marginal score derivative via finite difference of normalized conditional logprob.
     if stress==1 and k%3==0:
      one=np.eye(n)[a[0,k]];ana=one-mm
      eps=1e-5
      for i in range(n):
       for v in range(n):
        def f(delta):
         zz=z.copy();zz[0,i,v]+=delta;ss=zz[0,np.arange(n),x].sum(1);return zz[0,np.arange(n),a[0,k]].sum()-np.logaddexp.reduce(ss)
        fd=(f(eps)-f(-eps))/(2*eps);assert abs(fd-ana[i,v])<1e-7
     if mode==2 or (mode==1 and not r[0,k]):blocked.add(tuple(a[0,k]))
     cases+=1
 print('verified',cases);Path('sampler_verified.json').write_text(json.dumps(dict(explicit_cases=cases,finite_difference_checked=True,stress_scales=[1,50,100]),indent=2))
if __name__=='__main__':verify()
