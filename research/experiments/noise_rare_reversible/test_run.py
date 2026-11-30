import unittest,numpy as np,run
class Tests(unittest.TestCase):
 def test_gradient(self):
  rng=np.random.default_rng(9);w=run.init(42);s,_=run.starts('goal4',3,rng);eps=.3*rng.standard_normal((run.TICKS,3,run.H),dtype='f');p,ca=run.forward(w,s,eps,True);y=np.array([1,2,3]);dl=-p.copy();dl[np.arange(3),y]+=1;g=run.backward(w,ca,dl)
  def loss():return np.log(run.forward(w,s,eps)[0][np.arange(3),y]).sum()
  for k in w:
   ix=tuple(0 for _ in w[k].shape);o=w[k][ix];h=.001;w[k][ix]=o+h;a=loss();w[k][ix]=o-h;b=loss();w[k][ix]=o;self.assertAlmostEqual(float(g[k][ix]),float((a-b)/(2*h)),delta=.003)
 def test_exact(self):
  w={k:np.zeros_like(v) for k,v in run.init(42).items()};self.assertAlmostEqual(run.exact_root(w),39/32**10,places=23)
if __name__=='__main__':unittest.main()
