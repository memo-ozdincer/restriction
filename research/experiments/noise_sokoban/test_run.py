import unittest
import numpy as np
import run
class Tests(unittest.TestCase):
    def test_generator(self):
        for n in (1,2):
            for lo,hi in [(1,3),(4,6)]:
                for f,g,b,p,k in run.bank(83,8,n,lo,hi):
                    self.assertEqual(run.dist(f,b,p,g,hi),k)
                    self.assertTrue(lo<=k<=hi)
                    for a in run.actions(f,b,p):
                        self.assertEqual(run.push(b,a),run.primitive_replay(f,b,p,a[3]))
    def test_disjoint(self):
        t,e=run.banks(16)
        sets=[set(map(run.key,t))]+[set(map(run.key,b)) for b in e.values()]
        for i,a in enumerate(sets):
            for b in sets[i+1:]:self.assertFalse(a&b)
    def test_backward(self):
        rng=np.random.default_rng(41)
        b=run.bank(3,3,2,1,3)
        x,m,c,v,aa=run.setup(b,[(z[2],z[3]) for z in b]);P=run.init(42)
        p,cache=run.forward(P,x,m,c,v,6,'fixed',rng)
        # Legal logit gradient of negative log probability first legal action
        dl=p.copy();dl[:,0]-=1
        g=run.backward(P,cache,dl)
        def loss():
            p,_=run.forward(P,x,m,c,v,6,'fixed',rng)
            return -np.log(p[:,0]).sum()
        for k in P:
            idx=np.unravel_index(np.argmax(np.abs(g[k])),g[k].shape);o=P[k][idx]
            eps=.001
            P[k][idx]=o+eps;a=loss();P[k][idx]=o-eps;b=loss();P[k][idx]=o
            self.assertAlmostEqual(float(g[k][idx]),float((a-b)/(2*eps)),delta=.002)
    def test_rollout(self):
        for k in ('fixed','noise','logit'):
            g,w=run.rollout(run.init(42),run.bank(1,4,2,1,3),4,6,k,np.random.default_rng(2),np.random.default_rng(3))
            self.assertTrue(0<=w<=16)
            self.assertTrue(all(np.all(np.isfinite(v)) for v in g.values()))
if __name__=='__main__':unittest.main()
