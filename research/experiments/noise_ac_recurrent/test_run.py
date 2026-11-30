import unittest,numpy as np,run
class Test(unittest.TestCase):
 def test_gradient(self):
  run.b.F=np.random.default_rng(4).normal(size=(4,100)).astype('f');run.b.T=np.zeros((4,12),int)
  p=run.Policy(2);s=np.arange(4);a=np.array([1,2,3,4]);adv=np.array([1.,-1.,.5,-.5],'f');e=np.random.default_rng(1).normal(0,.3,(4,3,32)).astype('f');g=p.grads(s,a,adv,e,4)
  def loss():return (np.log(p.forward(s,e)[np.arange(4),a])*adv).mean()
  for k in range(5):
   ix=tuple(0 for _ in p.w[k].shape);old=p.w[k][ix];h=.001;p.w[k][ix]=old+h;v=loss();p.w[k][ix]=old-h;w=loss();p.w[k][ix]=old;self.assertAlmostEqual(float(g[k][ix]),float((v-w)/(2*h)),delta=.001)
if __name__=='__main__':unittest.main()
