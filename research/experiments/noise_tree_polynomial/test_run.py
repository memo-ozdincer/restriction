import unittest,numpy as np
import run
class Tests(unittest.TestCase):
 def test_gradient(self):
  w=run.init(5,1,4);c=np.array([[0,1,2],[3,2,0]]);weights=np.array([.4,-.2],'f')
  def sample():return run.sample(w,5,2,np.random.default_rng(7),np.random.default_rng(8),True,True,forced=c)[1]
  def loss():return -sum(np.log(p[np.arange(2),q])@weights for *_,p,q in sample())
  g=run.grad(w,sample(),weights)
  for k in w:
   ix=tuple(0 for _ in w[k].shape);old=w[k][ix];d=.001;w[k][ix]=old+d;a=loss();w[k][ix]=old-d;b=loss();w[k][ix]=old
   self.assertAlmostEqual(float(g[k][ix]),float((a-b)/(2*d)),delta=.001)
 def test_tree(self):
  w=run.init(26,1);c,_=run.sample(w,26,100,np.random.default_rng(2),np.random.default_rng(3),True)
  for row in c:
   p,y=run.verify(26,13,row);self.assertEqual(p[0],1);self.assertEqual(p[1],26)
if __name__=='__main__':unittest.main()
