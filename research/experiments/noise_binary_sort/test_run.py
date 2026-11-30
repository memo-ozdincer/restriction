import unittest,numpy as np
import run
class Tests(unittest.TestCase):
 def test_verifier(self):
  x,y=run.tasks(np.random.default_rng(3),20,5)
  self.assertTrue(all(run.verify(a,b) for a,b in zip(x,y)))
  for a,b in zip(x,y):
   c=b.copy();c[0]=1-c[0];self.assertFalse(run.verify(a,c))
 def test_gradient(self):
  w=run.init(42,4);x,y=run.tasks(np.random.default_rng(2),3,4);dl=np.random.default_rng(7).normal(0,.1,y.shape).astype('f')
  noise=np.random.default_rng(5).normal(0,.1,(3,3,4,4)).astype('f')
  _,_,ca=run.forward(w,x,3,noise,True);g=run.backward(w,ca,dl)
  for key,index in (('self',(0,1)),('left',(1,2)),('right',(0,2)),('obs',(1,1)),('out',(0,))):
   old=w[key][index];eps=.001;w[key][index]=old+eps;z1=run.forward(w,x,3,noise)[1];w[key][index]=old-eps;z2=run.forward(w,x,3,noise)[1];w[key][index]=old
   self.assertAlmostEqual(float(((z1-z2)*dl).sum()/(2*eps)),float(g[key][index]),places=3)
 def test_budget(self):
  w=run.init(42,4);x,y=run.tasks(np.random.default_rng(2),3,4)
  for mode in run.MODES:
   _,d=run.batch(w,x,y,4,mode,np.random.default_rng(4),np.random.default_rng(5));self.assertEqual(d['attempts'],12);self.assertEqual(d['forward_node_ticks'],864);self.assertEqual(d['backward_node_ticks'],288)
if __name__=='__main__':unittest.main()
