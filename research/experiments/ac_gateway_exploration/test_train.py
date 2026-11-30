import copy,unittest
import numpy as np
import train as t
r=t.r
class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        r.CAP=7;r.ST,r.T,r.L=r.graph(r.CAP);r.F=r.encode(r.ST);r.LOW=np.arange(len(r.ST),dtype=np.int32)
    def test_temperature_one(self):
        p=r.Policy(42);s=np.arange(min(30,len(r.ST)))
        np.testing.assert_array_equal(p.probs(s),t.probs(p,s,np.ones(len(s),np.float32)))
        roots=np.array([2,3,4,5,6,7,8,9],np.int32)
        a=r.rollout([p],roots,roots.copy(),[[]]*len(roots),16,np.random.default_rng(8))
        b=t.rollout(p,roots,16,np.random.default_rng(8),np.random.default_rng(33),'ordinary')
        np.testing.assert_array_equal(a['S'],b[0]);np.testing.assert_array_equal(a['AC'],b[1])
        np.testing.assert_array_equal(a['R'],b[2]);np.testing.assert_array_equal(a['won'],b[4]);self.assertEqual(a['replay_moves'],b[5])
    def test_gradient(self):
        p=r.Policy(42)
        s=np.arange(20);temp=np.resize(np.array([1,2,4],np.float32),len(s))
        q=t.probs(p,s,temp);aa=q.argmax(axis=1);adv=np.linspace(-1,1,len(s),dtype=np.float32)
        g=t.gradient(p,s,aa,adv,temp)
        def f():
            return np.mean(adv*np.log(t.probs(p,s,temp)[np.arange(len(s)),aa]))
        for i,j in [(0,(8,3)),(1,(3,)),(2,(2,4)),(3,(2,))]:
            orig=p.w[i][j].copy();eps=.001
            p.w[i][j]=orig+eps;a=f();p.w[i][j]=orig-eps;b=f();p.w[i][j]=orig
            self.assertAlmostEqual(float(g[i][j]),float((a-b)/(2*eps)),delta=.0001)
    def test_legal_and_group_mixture(self):
        p=r.Policy(42);roots=np.repeat(np.arange(15,19),32).astype(np.int32)
        for arm in ('constant','episode','step'):
            S,AC,R,Te,won,m=t.rollout(p,roots,16,np.random.default_rng(9),np.random.default_rng(33),arm)
            active=S>=0
            assert np.all(r.T[S[active],AC[active]]>=0)
            assert np.all(np.isin(Te[active],[1,2,4]))
            if arm=='episode':
                for b in range(len(roots)):assert len(np.unique(Te[:,b][active[:,b]]))==1
            assert m==int((active&won[None,:]).sum())
if __name__=='__main__':unittest.main()
