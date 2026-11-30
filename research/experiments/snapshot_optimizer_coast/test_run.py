import json,unittest
from pathlib import Path
import numpy as np
import run,extract,corridor as c
class Tests(unittest.TestCase):
    def test_step(self):
        P=c.init_params(np.random.default_rng(2),3);m={k:np.ones_like(x)*.1 for k,x in P.items()};v={k:np.ones_like(x)*.2 for k,x in P.items()}
        old={k:x.copy() for k,x in P.items()}
        run.zero_step(P,m,v,101);self.assertTrue(all(np.any(P[k]!=old[k]) for k in P))
        for k in P:
            expected=old[k]-.003*(m[k]/(1-.9**101))/(np.sqrt(v[k]/(1-.999**101))+1e-8)
            np.testing.assert_array_equal(expected,P[k])
            np.testing.assert_allclose(m[k],.09);np.testing.assert_allclose(v[k],.1998)
    def test_zero_mom(self):
        P=c.init_params(np.random.default_rng(2),3);m={k:np.zeros_like(x) for k,x in P.items()};v={k:np.zeros_like(x) for k,x in P.items()}
        h=run.phash(P);run.zero_step(P,m,v,101);self.assertEqual(run.phash(P),h)
    def test_extract_and_mark(self):
        here=Path(__file__).parent;ref=here/'reference';meta=json.loads((ref/'metadata.json').read_text())['same-42']
        with np.load(ref/'same-42.npz') as r:
            P={k:r['P_'+k][-1] for k in extract.KEYS}
        self.assertEqual(run.phash(P),meta['captures'][-1]['parameter_hash'])
        S={k:run.audit.setup(c.bank(*b)) for k,b in run.t.BANKS.items()}
        self.assertTrue(run.mark(P,S)['signature'])
    def test_screen_threshold(self):
        self.assertTrue(run.candidate(.91,.99));self.assertTrue(run.candidate(.82,.6))
        self.assertFalse(run.candidate(.72,.4));self.assertFalse(run.candidate(.8,.7))
if __name__=='__main__':unittest.main()
