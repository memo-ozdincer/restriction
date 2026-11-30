import numpy as np,unittest
import cells as m
import trainer as tr
class Test(unittest.TestCase):
 def test_grad(self):
  rng=np.random.default_rng(21);ch=tr.tree(depth=2);x,y=tr.tasks('nand',rng,3,ch)
  for kind in ('tanh','gru','lstm','stateless'):
   w=m.init(kind,'nand',rng);eps=rng.normal(0,.3,(3,len(x),len(ch),m.WIDTH[kind])).astype('f')
   p,ca=m.forward(kind,w,x,ch,3,eps,True)
   dl=p.copy();dl[np.arange(len(y)),y]-=1;dl/=len(y);g=m.grad(kind,w,ca,dl)
   def loss():
    q,_=m.forward(kind,w,x,ch,3,eps);return -np.log(q[np.arange(len(y)),y]).mean()
   for k in w:
    # sample more than one coefficient per gate matrix.
    for idx in list(np.ndindex(w[k].shape))[::max(1,w[k].size//12)]:
     z=w[k][idx];w[k][idx]=z+.002;u=loss();w[k][idx]=z-.002;v=loss();w[k][idx]=z
     self.assertAlmostEqual(float(g[k][idx]),float((u-v)/.004),delta=.00015,msg=(kind,k,idx))
 def test_tanh_identity(self):
  rng=np.random.default_rng(21);ch=tr.tree(depth=3);x,y=tr.tasks('nand',rng,3,ch);w=m.init('tanh','nand',rng)
  eps=rng.normal(0,.3,(6,len(x),len(ch),16)).astype('f');p,ca=m.forward('tanh',w,x,ch,6,eps,True);q,cb=tr.forward(w,x,ch,6,eps,True)
  self.assertTrue(np.array_equal(p,q));dl=p.copy();dl[np.arange(len(y)),y]-=1
  g=m.grad('tanh',w,ca,dl);b=tr.grad(w,cb,dl)
  self.assertTrue(all(np.array_equal(g[k],b[k]) for k in w))
 def test_sign_ste(self):
  rng=np.random.default_rng(4);ch=tr.tree(depth=2);x,y=tr.tasks('nand',rng,4,ch);w=m.init('sign','nand',rng);p,ca=m.forward('sign',w,x,ch,6,None,True)
  self.assertTrue(np.all(np.abs(ca[2])==1));dl=p.copy();dl[np.arange(len(y)),y]-=1
  g=m.grad('sign',w,ca,dl);self.assertTrue(all(np.isfinite(v).all() for v in g.values()))
if __name__=='__main__':unittest.main()
