import unittest
import numpy as np
import train,base

class Tests(unittest.TestCase):
    def fixture(self):
        P=base.init_params(np.random.default_rng(2),4);bs=base.bank(8,2,2,1,2)
        nb,mask,x=base.pack(bs);pos=np.array([b.root for b in bs]);ca=np.array([[p[0] for p in b.options[b.root]] for b in bs]);alt=x.copy()
        for i,b in enumerate(bs):alt[i,b.target,1]=0;alt[i,next(t for t in b.leaves if t!=b.target),1]=1
        return P,bs,nb,mask,x,alt,pos,ca
    def test_reset_equals_six_ticks(self):
        P,bs,nb,mask,x,alt,pos,ca=self.fixture();rng=np.random.default_rng(4)
        p,c,_,_=train.two_segment(P,nb,mask,x,alt,pos,ca,rng,'reset');q,_,c0,_,_=base.forward(P,nb,mask,x,pos,ca,np.full(2,6),6,rng)
        np.testing.assert_array_equal(p,q);dl=np.array([[.4,-.4],[.1,-.1]],'f');g=train.grad_two(P,c,dl);g0=base.backward(P,c0,dl)
        for k in g:np.testing.assert_array_equal(g[k],g0[k])
    def test_ordinary12_equals_contiguous(self):
        P,bs,nb,mask,x,alt,pos,ca=self.fixture();rng=np.random.default_rng(4)
        p,c,_,_=train.two_segment(P,nb,mask,x,alt,pos,ca,rng,'ordinary12');q,_,c0,_,_=base.forward(P,nb,mask,x,pos,ca,np.full(2,12),12,rng)
        np.testing.assert_array_equal(p,q);dl=np.array([[.4,-.4],[.1,-.1]],'f');g=train.grad_two(P,c,dl);g0=base.backward(P,c0,dl)
        for k in g:np.testing.assert_allclose(g[k],g0[k],atol=1e-6)
    def test_bptt_across_changed_goal(self):
        P,bs,nb,mask,x,alt,pos,ca=self.fixture();dl=np.array([[.4,-.4],[.1,-.1]],'f')
        def calc():
            pr,c,_,_=train.two_segment(P,nb,mask,x,alt,pos,ca,np.random.default_rng(4),'replan')
            return float((np.log(pr)*dl).sum()),c
        _,c=calc();g=train.grad_two(P,c,dl)
        for k,w in P.items():
            for ix in list(np.ndindex(w.shape))[:4]:
                old=float(w[ix]);e=.001;w[ix]=old+e;up,_=calc();w[ix]=old-e;dn,_=calc();w[ix]=old
                self.assertAlmostEqual(float(g[k][ix]),(up-dn)/(2*e),delta=.0005)
    def test_mode_budgets(self):
        P,bs,*_=self.fixture()
        for mode in train.MODES:
            g,c=train.batch(P,bs,4,*[np.random.default_rng(k) for k in (10,11,12)],mode)
            self.assertEqual(c['active_ticks'],192);self.assertEqual(c['backward_ticks'],192);self.assertEqual(c['attempts'],8)
            self.assertTrue(0<=c['wins']<=8);self.assertTrue(all(np.isfinite(v).all() for v in g.values()))
    def test_revision_same_equals_combined_root(self):
        P,bs,*_=self.fixture();report=train.revision(P,bs,6,6,False)
        expected=base.evaluate(P,bs,12)['mean_first_correct'];self.assertAlmostEqual(report['first_correct'],expected,places=6)
    def test_revision_no_prior_exact_matches_baseline(self):
        P,bs,*_=self.fixture();r=train.revision(P,bs,0,6);ref=base.evaluate(P,bs,6)
        self.assertAlmostEqual(r['exact_success'],ref['exact_mean_success'],places=6)
if __name__=='__main__':unittest.main()
