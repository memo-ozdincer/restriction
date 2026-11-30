import unittest
import numpy as np
import run,base
class Tests(unittest.TestCase):
 def test_integer_labels(self):
  for n in (8,32,256):
   x,y=run.tasks(np.random.default_rng(42),16,n);self.assertTrue(all(base.verify(z,b) for z,b in zip(x,y)))
   if n<63:
    xx,yy=base.tasks(np.random.default_rng(42),16,n,'random');self.assertTrue(np.array_equal(x,xx));self.assertTrue(np.array_equal(y,yy))
 def test_gradient_same_estimator(self):
  w,_,_,_=run.load();x,y=run.tasks(np.random.default_rng(1),24,5)
  a,s=base.batch(w,x,y,16,'fixed',np.random.default_rng(2),np.random.default_rng(3));b,t=run.batch(w,x,y,16,6,np.random.default_rng(2))
  for k in a:self.assertTrue(np.allclose(a[k],b[k],atol=1e-7),k)
  self.assertEqual(s['wins'],t['wins']); self.assertEqual(s['mixed'],t['mixed'])
 def test_schedule(self):
  for n in (58_000_000,580_000_000):
   for mode in run.MODES:
    p=run.schedule(mode,n);self.assertLessEqual(sum(2*24*16*(w+1)*2*w for w in p),n)
    if mode.startswith('curriculum'):self.assertEqual(sorted(set(p)),list(run.WIDTHS))
 def test_mixed_prob(self):
  q=np.array([0.,1e-30,.1,.5,1.]);p=run.mixed_prob(q,16)
  self.assertEqual(p[0],0.);self.assertAlmostEqual(p[1]/1e-30,16.);self.assertAlmostEqual(p[2],1-.9**16-.1**16);self.assertEqual(p[-1],0.)
if __name__=='__main__':unittest.main()
