import unittest, copy
import run
import corridor as c
import numpy as np
class Tests(unittest.TestCase):
 def test_exact_fork_and_momentum(self):
    P=c.init_params(np.random.default_rng(42),12);m={k:np.ones_like(v)*.01 for k,v in P.items()};v={k:np.ones_like(z)*.01 for k,z in P.items()};rngs=[np.random.default_rng(i) for i in range(3)]
    P2,m2,v2,r2=copy.deepcopy((P,m,v,rngs));self.assertEqual(run.digest(P,m,v,rngs),run.digest(P2,m2,v2,r2))
    g={k:np.zeros_like(z) for k,z in P.items()};c.update(P,m,v,g,601,.003);self.assertTrue(any(not np.array_equal(P[k],P2[k]) for k in P))
    m2={k:np.zeros_like(z) for k,z in P2.items()};v2=copy.deepcopy(m2);before=copy.deepcopy(P2);c.update(P2,m2,v2,g,1,.003);self.assertTrue(all(np.array_equal(P2[k],before[k]) for k in P2))
 def test_matched_budget(self):
    X=c.init_params(np.random.default_rng(1),12);boards=c.bank(42,3,2,1,2)
    for mode in ('fixed','hidden_noise'):
      _,a=c.weighted_training_batch(X,boards,4,np.random.default_rng(5),np.random.default_rng(6),mode)
      self.assertEqual(a['active_ticks'],144);self.assertEqual(a['padded_ticks'],240)
if __name__=='__main__':unittest.main()
