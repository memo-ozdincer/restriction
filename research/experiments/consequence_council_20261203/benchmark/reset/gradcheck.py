import numpy as np
import jax,jax.numpy as jnp
from pathlib import Path
from train import trunk,logits,backward,kn
P=Path(__file__).resolve().parent;w=dict(np.load('/tmp/consequence-reset-weights4.npz'));rng=np.random.default_rng(32);x=rng.integers(2,size=(8,16)).astype('f');g=rng.normal(size=(8,12)).astype('f')/8
wj={k:jnp.asarray(v) for k,v in w.items()}
def net(p,x):
 for k in (0,3,6):
  a,b,c=map(kn,(k,k+1,k+2));s=x@p[a+'/w']+p[a+'/b'];u=jax.nn.elu(s);v=jax.nn.elu(u@p[b+'/w']+p[b+'/b']);x=jax.nn.elu(v@p[c+'/w']+p[c+'/b']+s)
 return x@p['linear_9/w']+p['linear_9/b']
y=np.asarray(net(wj,x));z=logits(w,x);gg=jax.grad(lambda p:jnp.sum(net(p,x)*g))(wj);q=backward(w,x,g)
print('forward max',np.max(np.abs(y-z)))
for k in q:
 ref=np.asarray(gg[k]);err=np.abs(q[k]-ref).max();rel=err/max(1e-8,float(np.abs(ref).max()));print(k,float(err),float(rel));assert rel<1e-4
