import unittest
import numpy as np
import run

class Tests(unittest.TestCase):
    def test_enumeration(self):
        s,d,n,l=run.enumerate_states(2,3)
        self.assertEqual(len(s),360);self.assertEqual(d.max(),21);self.assertEqual(tuple(s[0]),run.goal(2,3))
        for i in range(len(s)):
            for a in range(4):
                if l[i,a]:
                    self.assertEqual(tuple(s[n[i,a]]),run.move_tuple(tuple(s[i]),a,2,3))
                    self.assertLessEqual(abs(int(d[i])-int(d[n[i,a]])),1)
                else:
                    with self.assertRaises(ValueError):run.move_tuple(tuple(s[i]),a,2,3)
    def test_features(self):
        s,d,*_=run.enumerate_states(2,3);x=run.features(s,2,3)
        self.assertTrue(np.all(x[0,:,2:4]==0));self.assertEqual(x[:,:,1].sum(),360)
    def test_gradient(self):
        e=run.make_env();s,d,ns,ok,x,bl,idx,val=e
        rng=np.random.default_rng(8);w=run.init(rng,4)
        x=x[2:5];bl=bl[2:5];eps=rng.normal(0,.1,(3,3,6,4)).astype('f')
        dl=rng.normal(size=(3,4)).astype('f')
        for noise in (None,eps):
            p,z,ca=run.forward(w,x,bl,idx,val,3,noise,True);g=run.backward(w,ca,dl)
            for k,a in w.items():
                for ix in list(np.ndindex(a.shape))[:4]:
                    old=a[ix];h=.004;a[ix]=old+h
                    plus=(run.forward(w,x,bl,idx,val,3,noise)[1]*dl).sum()
                    a[ix]=old-h;minus=(run.forward(w,x,bl,idx,val,3,noise)[1]*dl).sum();a[ix]=old
                    self.assertAlmostEqual(float(g[k][ix]),float((plus-minus)/(2*h)),delta=2e-4)
    def test_legal(self):
        s,d,ns,ok,x,bl,idx,val=run.make_env();w=run.init(np.random.default_rng(6),4)
        p,_,_=run.forward(w,x,bl,idx,val,6)
        self.assertTrue(np.all(p[~ok]==0));np.testing.assert_allclose(p.sum(1),1,atol=2e-7)
        for u in (0,0.1,.99,1-1e-12):
            a=run.sample_actions(p,np.full(len(p),u));self.assertTrue(np.all(ok[np.arange(len(p)),a]))
    def test_budget_and_rng(self):
        e=run.make_env();w=run.init(np.random.default_rng(6),4);streams=[]
        for mode in run.MODES:
            a=np.random.default_rng(9);n=np.random.default_rng(10)
            g,s=run.trainbatch(w,e,np.array([1,3,4]),4,mode,a,n,5,.1)
            self.assertEqual(s['episodes'],12);self.assertEqual(s['padded_actions'],60);self.assertEqual(s['forward_ticks'],360)
            self.assertEqual(s['backward_ticks'],360);streams.append((a.random(),n.random()))
        self.assertEqual(len(set(streams)),1)
    def test_dp_is_optimality_bounded(self):
        w=run.init(np.random.default_rng(6),4);r=run.evaluate(w,run.make_env(),(6,),(1,12))
        self.assertTrue(all(x==0 for x in r['6-1']['by_distance'][1:]))
        self.assertTrue(all(x==0 for x in r['6-12']['by_distance'][12:]))
if __name__=='__main__': unittest.main()
