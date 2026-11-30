import unittest
import numpy as np
import run
import corridor as c
class Tests(unittest.TestCase):
    def test_terminal_enumeration(self):
        for spec in [(42,8,2,1,2),(43,8,3,3,4)]:
            bank=run.Bank(spec);P=c.init_params(np.random.default_rng(1),12)
            rows=bank.score(P,(6,18,32))
            for t,(p,cond) in rows.items():
                self.assertAlmostEqual(float(p.mean()),c.evaluate(P,bank.boards,t)['exact_mean_success'],places=6)
                self.assertEqual(cond.shape,(8,spec[2]))
    def test_selection_ignores_heldout(self):
        rows=[dict(native6=.99,robust=.91,**{'robust-coast5':.90},long=.2),
              dict(native6=.995,robust=.905,**{'robust-coast5':.905},long=.99)]
        before=run.pick(rows,'foo')
        rows[0]['long']=1.;rows[1]['long']=0.
        self.assertEqual(before,run.pick(rows,'foo'))
        self.assertEqual(before['native6'],1);self.assertEqual(before['robust'],0)
        self.assertEqual(before['robust-coast5'],1);self.assertEqual(before['robust-first'],0)
    def test_zero_coast(self):
        P=c.init_params(np.random.default_rng(2),12);z={k:np.zeros_like(v).tolist() for k,v in P.items()}
        q,d=run.coast(P,dict(optimizer_m=z,optimizer_v=z,update=100))
        self.assertEqual(d,0)
        self.assertTrue(all(np.array_equal(P[k],q[k]) for k in P))
if __name__=='__main__':unittest.main()
