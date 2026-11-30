import unittest
import numpy as np
import run
class Tests(unittest.TestCase):
 def test_exact_and_verify(self):
  for kind in ('cubic','bipartite','er'):
   A,e=run.graph(np.random.default_rng(42),8,kind)
   x,A2,M,G=run.make_train(np.random.default_rng(3),8,4,2)
   act=np.random.default_rng(5).integers(2,size=x.shape[:2]).astype('f')
   for o in ('cut','mis'):
    q=run.reward_fast(act,A2,o)
    z=np.concatenate([run.verify(act[j*2:j*2+2],z[1],o)[0] for j,z in enumerate(G)])
    self.assertTrue(np.allclose(q,z))
   c,i=run.exact(A,e)
   if kind=='bipartite':self.assertEqual((c,i),(12,4))
   self.assertLessEqual(c,len(e));self.assertLessEqual(i,8)
 def test_grad(self):
  rng=np.random.default_rng(1);w=run.init(rng,3);x,A,M,G=run.make_train(rng,8,2,2);eps=.3*rng.standard_normal((4,*x.shape[:2],3),dtype='f');p,ca=run.forward(w,x,M,4,eps,True)
  y=rng.integers(2,size=p.shape);g=run.backward(w,ca,p-y)
  def loss():
   p,_=run.forward(w,x,M,4,eps);return -np.log(np.where(y,p,1-p)).sum()
  for k in w:
   ix=tuple(0 for _ in w[k].shape);v=w[k][ix];h=.002;w[k][ix]=v+h;a=loss();w[k][ix]=v-h;b=loss();w[k][ix]=v
   self.assertAlmostEqual(float(g[k][ix]),float((a-b)/(2*h)),delta=.004)
if __name__=='__main__':unittest.main()
