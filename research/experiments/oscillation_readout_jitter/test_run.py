import unittest
import numpy as np
import base,replication as rep,run
class Test(unittest.TestCase):
    def test_fixed_padded_exact(self):
        boards=[base.make_board(np.random.default_rng(i)) for i in range(3)]
        p=base.init_params(np.random.default_rng(9),4)
        for mode,fixed in zip(run.MODES,run.FIXED_MODES):
            a,b,c,d=(np.random.default_rng(i) for i in range(4))
            g,cnt,_=rep.batch(p,boards,4,a,b,c,d,fixed)
            a,b,c,d=(np.random.default_rng(i) for i in range(4))
            g2,cnt2,_=run.batch(p,boards,4,a,b,c,d,mode,True)
            for k in g:np.testing.assert_array_equal(g[k],g2[k])
            for k in cnt:self.assertEqual(cnt[k],cnt2[k])
            self.assertEqual(cnt2['padded_ticks'],360)
    def test_uniform_balanced(self):
        r=np.random.default_rng(42);s=run.schedule(r,50000,4)
        self.assertTrue(np.all(s.reshape(-1,4).sum(1)==24))
        np.testing.assert_allclose(np.bincount(s,minlength=10)[3:]/len(s),1/7,atol=.005)
    def test_budget_and_verifier(self):
        p=base.init_params(np.random.default_rng(0),4)
        boards=[base.make_board(np.random.default_rng(i)) for i in range(3)]
        for mode in run.MODES:
            _,cnt,h=run.batch(p,boards,4,*[np.random.default_rng(i) for i in range(4)],mode)
            self.assertEqual(cnt['active_ticks'],288)
            self.assertEqual(cnt['padded_ticks'],360)
            self.assertEqual(h.sum(),24)
            self.assertEqual(h@np.arange(16),288)
if __name__=='__main__':unittest.main()
