import numpy as np
import unittest
import baseline as b
from gradient import grad,pack,combine,projected_train
class Tests(unittest.TestCase):
    def test_projection(self):
        g=np.array([[1.,0],[-1.,1]])
        h,d=combine(g,g.sum(0),np.random.default_rng(1))
        self.assertEqual(d['conflicts'],1)
        self.assertAlmostEqual(np.linalg.norm(h),np.linalg.norm(g.sum(0)))
        np.testing.assert_array_equal(h,np.array([1.,3.])/np.sqrt(10))
    def test_no_conflict(self):
        g=np.array([[1.,0],[1.,1]])
        sumg=np.array([2.00000002,1])
        h,d=combine(g,sumg,np.random.default_rng(1))
        np.testing.assert_array_equal(h,sumg)
        self.assertEqual(d['conflicts'],0)
    def test_zero(self):
        h,d=combine([[1.,0],[-1.,0]],[0.,0.],np.random.default_rng(1))
        np.testing.assert_array_equal(h,[0.,0.])
    def test_aggregate_and_no_conflict_original(self):
        b.ST,b.T,b.L=b.graph(5);b.F=b.encode(b.ST)
        n=100;rs=np.random.default_rng(43)
        S=rs.integers(len(b.ST),size=n)
        A=np.array([rs.choice(np.flatnonzero(b.T[i]>=0)) for i in S])
        V=rs.normal(size=n).astype('f')
        roots=np.zeros(n,int)
        p=b.Policy(0);q=b.Policy(0)
        self.assertTrue(p.train(S,A,V));updated,diag=projected_train(q,S,A,V,roots,rs)
        self.assertTrue(updated);self.assertEqual(p.digest(),q.digest());self.assertEqual(diag['aggregate_delta'],0)
        groups=np.arange(n)%4
        g=pack(grad(p,S,A,V,n)); gs=[pack(grad(p,S[groups==i],A[groups==i],V[groups==i],n)) for i in range(4)]
        np.testing.assert_allclose(np.sum(gs,axis=0),g,atol=5e-8,rtol=1e-5)
if __name__=='__main__':unittest.main()
