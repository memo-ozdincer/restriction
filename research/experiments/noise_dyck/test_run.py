import unittest
import numpy as np
import run

class Tests(unittest.TestCase):
 def test_generator(self):
  for width in (6,8,10,12,16,32,64):
   for kind in ('balanced','deep','prefix'):
    x,y=run.tasks(np.random.default_rng(42),20,width,kind)
    self.assertEqual(y.sum(),10)
    self.assertTrue(np.all(x[:,1:,0].sum(1)==width//2))
    self.assertTrue(np.all(x[:,1,0]==1))
    self.assertTrue(np.all(x[:,-1,0]==0))
    np.testing.assert_array_equal(y,[run.scalar_verify(row) for row in x])
 def test_catalan(self):
  for n in range(1,8):
   import math
   self.assertEqual(run.completions(2*n,0),math.comb(2*n,n)//(n+1))
 def test_prefix_pairs(self):
  x,y=run.tasks(np.random.default_rng(42),20,32,'prefix')
  np.testing.assert_array_equal(x[y==0,7:],x[y==1,7:])
  w=run.init(np.random.default_rng(44),8)
  _,l,_=run.forward(w,x,26)
  np.testing.assert_allclose(l[y==0],l[y==1],rtol=1e-7,atol=1e-8)
 def test_budget_streams(self):
  w=run.init(np.random.default_rng(44),8)
  x,y=run.tasks(np.random.default_rng(42),8,10)
  res=[]
  for mode in run.MODES:
   a=np.random.default_rng(31);n=np.random.default_rng(32)
   g,d=run.batch(w,x,y,4,mode,a,n)
   self.assertEqual(d['node_ticks'],4*11*32*11)
   res.append((a.bit_generator.state,n.bit_generator.state,d['attempts']))
  self.assertTrue(all(r==res[0] for r in res))
 def test_gradient(self):
  w=run.init(np.random.default_rng(44),3)
  x,y=run.tasks(np.random.default_rng(42),4,6)
  noise=np.random.default_rng(9).normal(0,.1,(4,4,7,3)).astype('f')
  _,l,ca=run.forward(w,x,4,noise,True)
  dl=np.array([.1,-.2,.3,.4],'f');g=run.backward(w,ca,dl)
  for name in w:
   idx=(0,)*w[name].ndim;old=w[name][idx];e=.002
   w[name][idx]=old+e;plus=run.forward(w,x,4,noise)[1]@dl
   w[name][idx]=old-e;minus=run.forward(w,x,4,noise)[1]@dl
   w[name][idx]=old
   self.assertAlmostEqual(float(g[name][idx]),float((plus-minus)/(2*e)),places=4)
if __name__=='__main__':unittest.main()
