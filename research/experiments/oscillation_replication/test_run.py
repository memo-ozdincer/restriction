import unittest
import numpy as np
import base,prior_train as prior,run

class Test(unittest.TestCase):
    def test_historical_gradient(self):
        boards=[base.make_board(np.random.default_rng(i)) for i in range(3)]
        p=base.init_params(np.random.default_rng(9),4)
        for mode in ('ordinary12','replan','replan_interrupt','reset'):
            a,b,c=(np.random.default_rng(i) for i in range(3))
            g,count=prior.batch(p,boards,4,a,b,c,mode)
            a,b,c,d=(np.random.default_rng(i) for i in range(4))
            g2,c2,bh=run.batch(p,boards,4,a,b,c,d,mode)
            for k in g:np.testing.assert_array_equal(g[k],g2[k])
            for k in c2:self.assertEqual(count[k],c2[k])
    def test_jitter_compute(self):
        boards=[base.make_board(np.random.default_rng(i)) for i in range(4)]
        p=base.init_params(np.random.default_rng(8),4)
        for mode in run.MODES:
            rngs=[np.random.default_rng(i) for i in range(4)]
            _,c,bh=run.batch(p,boards,4,*rngs,mode)
            self.assertEqual(c['active_ticks'],16*2*12)
            self.assertEqual(c['active_ticks'],c['backward_ticks'])
            self.assertEqual(bh.sum(),32)
    def test_metrics(self):
        t=np.tile(np.array([.1,.9,.5,.1,.9])[:,None],(1,2))
        m=run.metrics(t,1)
        self.assertEqual(m['repeated_reversal_fraction'],1)
        self.assertEqual(m['mean_hysteresis_crossings'],3)
    def test_trace_matches_base(self):
        p=base.init_params(np.random.default_rng(7),4)
        boards=base.bank(1,8,2,4,6)
        fresh,_=run.root_traces(p,boards,12)
        for ticks in (6,12):
            a=base.evaluate(p,boards,ticks)['mean_first_correct']
            self.assertAlmostEqual(a,float(fresh[ticks-1].mean()),places=6)
if __name__=='__main__':unittest.main()
