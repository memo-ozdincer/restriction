import unittest, numpy as np
from environment import *
import train

class Tests(unittest.TestCase):
    def test_exact_edges(self):
        states,tr,dist=graph(7)
        for i,s in enumerate(states):
            for a in range(A):
                t=independent_step(s,a)
                self.assertEqual(t,step(s,a))
                self.assertEqual(states[tr[i,a]],t if sum(map(len,t))<=7 else s)
                if tr[i,a]!=i:self.assertIn(i,tr[tr[i,a]])
                self.assertLessEqual(abs(int(dist[i])-int(dist[tr[i,a]])),1)
    def test_distance_certificate(self):
        states,tr,d=graph(7)
        for i,s in enumerate(states):
            if d[i]:
                self.assertTrue(any(d[k]==d[i]-1 for k in tr[i]))
    def test_common_prefix(self):
        rng=np.random.default_rng(12)
        states,tr,d=graph(7); f=features(states,train.CAP)
        env=(states,tr,d,f,[],[])
        p=train.init(rng,f.shape[1]); roots=rng.choice(np.where(d==2)[0],train.B)
        lib=np.full((train.K,4),-1)
        old=train.CAP;train.CAP=7
        try:
            a,g,t=train.run_rollout(p,env,roots,np.random.default_rng(8),'primitive',lib,True)
            b,h,u=train.run_rollout(p,env,roots,np.random.default_rng(8),'endogenous',lib,True,np.ones(train.B,bool))
        finally:train.CAP=old
        self.assertEqual(a,b)
        for k in g: np.testing.assert_equal(g[k],h[k])
        np.testing.assert_equal(t,u)
    def test_chunk_replay_and_cost(self):
        rng=np.random.default_rng(98)
        states,tr,d=graph(7); f=features(states,train.CAP)
        # under cap 7 audit assumes CAP10; use CAP7 temporarily.
        old=train.CAP; train.CAP=7
        try:
            env=(states,tr,d,f,[],[]);p=train.init(rng,f.shape[1]);roots=rng.choice(np.where(d==2)[0],train.B);lib=np.full((train.K,4),-1)
            p['c'][A:]=10
            for mode in ('random','frequency','endogenous'):
                for j,l in enumerate(train.LENS):lib[j,:l]=rng.integers(A,size=l)
                res,g,t=train.run_rollout(p,env,roots,rng,mode,lib,True)
                self.assertEqual(res['hits'],res['verified'])
                self.assertLessEqual(res['actions'],train.B*train.H)
                self.assertTrue(all(np.isfinite(x).all() for x in g.values()))
        finally:train.CAP=old

if __name__=='__main__':unittest.main()
