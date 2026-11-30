import unittest, numpy as np
import base,run

class Tests(unittest.TestCase):
    def setUp(self):
        self.P=base.init_params(np.random.default_rng(2),4)
        self.boards=base.bank(3,3,2,1,2)
        bs=[b for b in self.boards for _ in range(2)]
        self.nb,self.mask,self.x=base.pack(bs)
        self.pos=np.array([b.root for b in bs])
        self.cand=np.array([[p[0] for p in b.options[b.root]] for b in bs])
        self.ticks=np.full(len(bs),6)
    def forward(self,mode):
        return run.variant(self.P,self.nb,self.mask,self.x,self.pos,self.cand,self.ticks,10,np.random.default_rng(5),mode,2)
    def test_original_exact(self):
        for mode,old in [('fixed','fixed'),('all','hidden_noise')]:
            p,h,*_=self.forward(mode)
            q,j,*_=base.forward(self.P,self.nb,self.mask,self.x,self.pos,self.cand,self.ticks,10,np.random.default_rng(5),old)
            np.testing.assert_array_equal(p,q);np.testing.assert_array_equal(h,j)
            g,c=run.batch(self.P,self.boards,2,np.random.default_rng(4),np.random.default_rng(5),mode)
            j,d=base.weighted_training_batch(self.P,self.boards,2,np.random.default_rng(4),np.random.default_rng(5),old)
            for k in g:np.testing.assert_array_equal(g[k],j[k])
            self.assertEqual(c['wins'],d['wins'])
    def test_clipped(self):
        self.assertTrue(np.all(np.abs(self.forward('clipped')[1])<=1))
    def test_gradients(self):
        dl=np.random.default_rng(8).normal(size=(6,2)).astype('f')
        for mode in ('pre','clipped','early','final','shared'):
            _,h,c,*_=self.forward(mode)
            g=base.backward(self.P,c,dl)
            def loss():
                _,_,c,*_=self.forward(mode)
                return float(np.sum((c[3]@self.P['out'])*dl))
            for key,idx in [('self',(1,2)),('near',(0,3)),('obs',(1,2)),('bias',(0,)),('out',(1,))]:
                orig=self.P[key][idx];eps=.001
                self.P[key][idx]=orig+eps;hi=loss();self.P[key][idx]=orig-eps;lo=loss()
                self.P[key][idx]=orig
                self.assertAlmostEqual((hi-lo)/(2*eps),float(g[key][idx]),delta=.001, msg=mode+key)
    def test_budget_match(self):
        rows=[]
        for mode in run.MODES:
            _,c=run.batch(self.P,self.boards,2,np.random.default_rng(4),np.random.default_rng(5),mode);rows.append(c)
        for k in ('active_forward','padded_forward','active_backward','padded_backward','attempts'):
            self.assertEqual(len(set(c[k] for c in rows)),1)
    def test_matched_behavior(self):
        p,h,*_=self.forward('all');q,j,*_=self.forward('matched')
        np.testing.assert_array_equal(p,q);np.testing.assert_array_equal(h,j)
        g,c=run.batch(self.P,self.boards,2,np.random.default_rng(4),np.random.default_rng(5),'all')
        j,d=run.batch(self.P,self.boards,2,np.random.default_rng(4),np.random.default_rng(5),'matched')
        self.assertEqual(c,d);self.assertTrue(any(not np.array_equal(g[k],j[k]) for k in g))
    def test_shared(self):
        _,h,*_=self.forward('shared')
        np.testing.assert_array_equal(h[::2],h[1::2])

if __name__=='__main__':unittest.main()
