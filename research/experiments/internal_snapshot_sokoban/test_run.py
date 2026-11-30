import unittest
import numpy as np
import run,base

class Tests(unittest.TestCase):
    def test_native(self):
        for n in (1,2):
            for f,g,b,p,k in base.bank(83,8,n,1,3):
                self.assertEqual(base.dist(f,b,p,g,3),k)
                for a in base.actions(f,b,p):
                    self.assertEqual(base.push(b,a),base.primitive_replay(f,b,p,a[3]))
    def test_disjoint(self):
        t,e=base.banks(8)
        sets=[set(map(base.key,t))]+[set(map(base.key,b)) for b in e.values()]
        for i,a in enumerate(sets):
            for b in sets[i+1:]:self.assertFalse(a&b)
    def test_contiguous_and_shared_gradient(self):
        P=base.init(42);boards=base.bank(3,2,2,1,3)
        bs=[boards[0],boards[0],boards[1],boards[1]]
        x,m,c,v,_=base.setup(bs,[(z[2],z[3]) for z in bs])
        p0,ca0=base.forward(P,x,m,c,v,6,'fixed',np.random.default_rng(31))
        ix=np.array([0,0,3,3]);dl=p0.copy();dl[:,0]-=1
        # Dummy shared donor with identical deterministic values gives identical gradient.
        rng=np.random.default_rng(31)
        _,h,pc=run.forward(P,x,m,c,v,3,rng,0)
        p1,_,ca=run.forward(P,x,m,c,v,3,rng,0,h[ix])
        g,dh=run.backward(P,ca,dl);don=np.zeros_like(h);np.add.at(don,ix,dh)
        pre,_=run.backward(P,pc,np.zeros_like(dl),don)
        g0=base.backward(P,ca0,dl)
        np.testing.assert_allclose(p0,p1,atol=1e-7)
        for k in P:np.testing.assert_allclose(g[k]+pre[k],g0[k],atol=1e-6)
        def objgrad():
            rng=np.random.default_rng(93)
            _,h,pc=run.forward(P,x,m,c,v,3,rng,.1)
            p,_,ca=run.forward(P,x,m,c,v,3,rng,.1,h[ix]);dl=p.copy();dl[:,0]-=1
            g,dh=run.backward(P,ca,dl);don=np.zeros_like(h);np.add.at(don,ix,dh)
            pre,_=run.backward(P,pc,np.zeros_like(dl),don)
            return float(-np.log(p[:,0]).sum()),{k:g[k]+pre[k] for k in P}
        _,g=objgrad()
        for k in P:
            j=np.unravel_index(np.argmax(np.abs(g[k])),g[k].shape);old=P[k][j]
            P[k][j]=old+.001;a,_=objgrad();P[k][j]=old-.001;b,_=objgrad();P[k][j]=old
            self.assertAlmostEqual((a-b)/.002,float(g[k][j]),delta=.002)
    def test_rollout_budget(self):
        P=base.init(42);boards=base.bank(1,4,2,1,3)
        c=[]
        for mode in ('fixed','independent','same'):
            gg,cc=run.rollout(P,boards,4,mode,*[np.random.default_rng(i) for i in (1,2,3)],sigma=0)
            c.append(cc)
            self.assertTrue(all(np.isfinite(a).all() for a in gg.values()))
        for k in ('attempts','ticks','node_ticks','wins','primitive_moves'):
            self.assertEqual(c[0][k],c[1][k]);self.assertEqual(c[0][k],c[2][k])
        self.assertEqual(c[0]['first_donor_reused'],0)
        self.assertGreater(c[2]['first_donor_reused'],0)

if __name__=='__main__':unittest.main()
