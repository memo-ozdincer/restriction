import unittest,copy
import numpy as np
import corridor as c
import retention as r
class Tests(unittest.TestCase):
    def test_zero_step_modes(self):
        P=c.init_params(np.random.default_rng(1),12);m={k:np.ones_like(z)*.1 for k,z in P.items()};v={k:np.ones_like(z)*.1 for k,z in P.items()};g={k:np.zeros_like(z) for k,z in P.items()};original=copy.deepcopy((P,m,v))
        clock,d,nz=r.step(P,m,v,g,'fixed-skipzero',600);self.assertEqual((clock,d,nz),(600,0.,False));self.assertTrue(all(np.array_equal(P[k],original[0][k]) for k in P))
        clock,d,nz=r.step(P,m,v,g,'fixed-retain',600);self.assertEqual(clock,601);self.assertGreater(d,0);self.assertFalse(nz)
    def test_fork_and_counts(self):
        x,w,h=r.reconstruct(42,3);y,w2,h2=r.reconstruct(42,3);self.assertEqual(r.digest(*x),r.digest(*y));self.assertEqual((w,h),(w2,h2))
    def test_momentum_only(self):
        P=c.init_params(np.random.default_rng(1),12);m={k:np.zeros_like(z) for k,z in P.items()};v=copy.deepcopy(m);g={k:np.ones_like(z) for k,z in P.items()}
        self.assertEqual(r.step(P,m,v,g,'fixed-momentum-only',600),(601,0.,True))
if __name__=='__main__':unittest.main()
