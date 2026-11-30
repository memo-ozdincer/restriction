import unittest, numpy as np
import run,carry
class Tests(unittest.TestCase):
 def test_big_arithmetic(self):
  for width in (64,128,256):
   for kind in ('balanced','propagate'):
    x,y=run.bank(width,kind,32,42);self.assertEqual(int(y.sum()),16);self.assertTrue(np.array_equal(y,[carry.scalar_verify(z) for z in x]))
 def test_sweep_equivalence(self):
  w=carry.init(np.random.default_rng(42),12);x,y=run.bank(64,'balanced',4,42);a=run.sweep(w,x,y,[6,12],1)
  for t in (6,12):
   p,_,_=carry.forward(w,x,t);self.assertAlmostEqual(a[str(t)]['exact'],float(np.where(y,p,1-p).mean()),places=7)
if __name__=='__main__':unittest.main()
