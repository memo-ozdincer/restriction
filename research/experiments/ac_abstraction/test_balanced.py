import unittest
import numpy as np
import train_balanced as t
from environment import graph,features,A
class Tests(unittest.TestCase):
    def test_allocated_conditional_groups(self):
        old=t.CAP;t.CAP=7
        try:
            s,tr,d=graph(7);f=features(s,t.CAP);env=(s,tr,d,f,[],[])
            rng=np.random.default_rng(99)
            p=t.init(rng,f.shape[1]);p['c'][A:]=-1000 # group choice must not depend on global logits
            roots=rng.choice(np.where(d==4)[0],512);lib=t.make_library({i:__import__('collections').Counter() for i in (2,3,4)},rng,'random')
            cs=dict(chunks=0,planned_chunk_tokens=0,programs=__import__('collections').Counter(),
                    decisions=0,eligible=0,allocated=0,executed_chunk_tokens=0)
            result,g,_=t.run_rollout(p,env,roots,rng,'endogenous',lib,True,forced=np.arange(512)%2==0,counters=cs)
            self.assertEqual(cs['allocated'],cs['chunks'])
            self.assertTrue(.20 < cs['allocated']/cs['eligible'] < .30)
            self.assertLessEqual(cs['executed_chunk_tokens'],cs['planned_chunk_tokens'])
            self.assertEqual(result['hits'],result['verified'])
            self.assertTrue(all(np.isfinite(v).all() for v in g.values()))
            self.assertAlmostEqual(float(g['c'][A:].sum()),0,places=5)
        finally:t.CAP=old
if __name__=='__main__':unittest.main()
