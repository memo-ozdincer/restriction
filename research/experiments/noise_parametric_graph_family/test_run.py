import unittest,numpy as np
import run
class Tests(unittest.TestCase):
 def test_adjoint(self):
  x,i,j=run.structure(10);r=np.random.default_rng(1);a=r.normal(size=(3,len(i),16)).astype('f');b=r.normal(size=a.shape).astype('f');self.assertAlmostEqual(float((run.aggregate(a,i,j,10)*b).sum()),float((a*run.aggregate(b,i,j,10)).sum()),delta=.001)
 def test_gradient(self):
  w=run.init(4);n=5;B=3;T=6;y=np.random.default_rng(1).integers(2,size=(B,10));weight=np.array([.2,-.1,.4],'f')
  def f():return run.forward(w,n,B,T,np.random.default_rng(4),True,True)
  p,ca=f();g=run.grad(w,ca,(p-y)*weight[:,None])
  def loss():return -float((np.log(np.where(y,f()[0],1-f()[0]))*weight[:,None]).sum())
  for k in w:
   ix=tuple(0 for _ in w[k].shape);old=w[k][ix];h=.001;w[k][ix]=old+h;a=loss();w[k][ix]=old-h;b=loss();w[k][ix]=old
   self.assertAlmostEqual(float(g[k][ix]),(a-b)/(2*h),delta=.002)
if __name__=='__main__':unittest.main()
