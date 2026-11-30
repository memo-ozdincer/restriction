import unittest,copy
import numpy as np
import run,base
class Tests(unittest.TestCase):
 def setUp(self):self.P,self.m,self.v,self.rr,self.row=run.load(42)
 def test_fork(self):
    self.assertEqual(self.row['checkpoint']['update'],100);self.assertTrue(np.array_equal(run.flat(self.P),run.flat(run.unflat(run.flat(self.P),{k:z.shape for k,z in self.P.items()}))))
 def test_adam_exact(self):
    P,m,v=copy.deepcopy((self.P,self.m,self.v));Q,n,x=copy.deepcopy((P,m,v));g={k:np.ones_like(a)*.005 for k,a in P.items()}
    base.update(P,m,v,g,101,.003);clock,norm,ap=run.update(Q,n,x,g,100,101,'adam')
    self.assertEqual(clock,101);self.assertTrue(ap);self.assertEqual(run.digest_arrays(P,m,v),run.digest_arrays(Q,n,x))
 def test_zero(self):
    for op in run.OPTIMIZERS:
      P,m,v=copy.deepcopy((self.P,self.m,self.v));g={k:np.zeros_like(a) for k,a in P.items()}
      old=run.flat(P).copy();state=run.digest_arrays(P,m,v);clock,norm,ap=run.update(P,m,v,g,100,101,op)
      self.assertEqual(norm,0)
      if op=='skipzero':self.assertEqual(clock,100);self.assertFalse(ap);self.assertEqual(run.digest_arrays(P,m,v),state)
      else:self.assertEqual(clock,101);self.assertTrue(ap)
      if op=='current':np.testing.assert_array_equal(run.flat(P),old);self.assertTrue(all(np.count_nonzero(a)==0 for a in m.values()))
 def test_episodes(self):
    e=run.episodes([(100,.7),(101,.92),(102,.85),(103,.79),(104,.91),(105,.95)])
    self.assertEqual(e['entries'],[101,104]);self.assertEqual(e['losses'],[103]);self.assertEqual(e['excursions'][0]['duration'],2)
if __name__=='__main__':unittest.main()
