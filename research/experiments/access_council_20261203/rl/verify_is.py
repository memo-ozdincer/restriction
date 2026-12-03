import itertools
import numpy as np
rng=np.random.default_rng(10012);cases=0
n=3;space=np.asarray(list(itertools.product(range(n),repeat=n)))
for scale in (1,20,100):
 for i in range(100):
  z=rng.normal(size=(n,n))*scale;native=np.exp(z-z.max(1,keepdims=True));native/=native.sum(1,keepdims=True);y=rng.integers(n,size=n);idx=np.flatnonzero((space==y).all(1))[0]
  scores=z[np.arange(n),space].sum(1);p=np.exp(scores-np.logaddexp.reduce(scores));k=rng.choice(np.flatnonzero(np.arange(len(space))!=idx),size=10,replace=False);allowed=np.setdiff1d(np.arange(len(space)),k);ss=scores[allowed];logZ=np.logaddexp.reduce(ss)-np.logaddexp.reduce(scores);q=np.exp(ss-np.logaddexp.reduce(ss));r=(space[allowed]==y).all(1)
  ans=(q*np.exp(logZ)*r)[:,None,None]*(np.eye(n)[space[allowed]]-native)
  exp=p[idx]*(np.eye(n)[y]-native);assert np.allclose(ans.sum(0),exp,rtol=1e-10,atol=1e-300)
  cases+=1
print('exact finite IS identity',cases)
