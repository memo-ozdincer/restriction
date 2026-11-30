import unittest,copy
import numpy as np
import run,base
class Tests(unittest.TestCase):
 def setUp(self):
    n,f,_=run.donors(0);self.n=n;self.f=f;self.w=run.hybrid(n,f)
 def test_transplant(self):
    for k,z in self.w.items():np.testing.assert_array_equal(z,(self.n if k in run.CORE else self.f)[k])
 def test_mask_counts(self):
    head=run.make_mask(self.w,'head',0);r=run.make_mask(self.w,'random',0)
    self.assertEqual(sum(x.sum() for x in head.values()),34)
    self.assertEqual(sum(x.sum() for x in r.values()),34)
    self.assertEqual(run.digest(r),run.digest(run.make_mask(self.w,'random',0)))
    self.assertNotEqual(run.digest(r),run.digest(head))
    self.assertEqual(sum(x.sum() for x in run.make_mask(self.w,'frozen',0).values()),0)
 def test_blocked_invariance(self):
    for mode in run.MODES:
        w=copy.deepcopy(self.w);m={k:np.zeros_like(z) for k,z in w.items()};v=copy.deepcopy(m)
        mask=run.make_mask(w,mode,0);g={k:np.ones_like(z) for k,z in w.items()}
        for i in range(1,4):run.masked_update(w,m,v,g,i,.003,mask,self.w)
        for k,z in w.items():np.testing.assert_array_equal(z[~mask[k]],self.w[k][~mask[k]])
        if mode!='frozen':self.assertTrue(any(np.any(w[k]!=self.w[k]) for k in w))
        else:self.assertEqual(run.digest(w),run.digest(self.w))
 def test_batch_rng_budget(self):
    x,y=base.tasks(np.random.default_rng(1),4,5,'random')
    a=np.random.default_rng(3);b=copy.deepcopy(a);g,c=run.batch(self.w,x,y,8,a);gg,cc=run.batch(self.w,x,y,8,b)
    self.assertEqual(c,cc);self.assertEqual(c['forward_ticks'],128);self.assertEqual(c['forward_node_ticks'],768)
    for k in g:np.testing.assert_array_equal(g[k],gg[k])
    self.assertEqual(run.rng_hash([a]),run.rng_hash([b]))
if __name__=='__main__':unittest.main()
