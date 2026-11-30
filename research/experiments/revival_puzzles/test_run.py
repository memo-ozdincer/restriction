import unittest, numpy as np
import run as r
import base as b
class Tests(unittest.TestCase):
    def test_baseline_exact(self):
        for domain in ('sliding','sokoban'):
            r.setup(domain);p=b.Pol(42);q=b.Pol(42)
            b.phase(p,42,0,4,'ordinary');r.phase(q,r.Bank(),42,0,4,'ordinary')
            self.assertEqual(p.digest(),q.digest())
            np.testing.assert_array_equal(b.exact(p),b.exact(q))
    def test_selector_and_roundtrip(self):
        r.setup('sliding');root=int(b.TRAIN[0]);rng=np.random.default_rng(3);ob=r.Bank()
        z=root
        for a1 in np.flatnonzero(b.T[z]>=0):
            new=int(b.T[z,a1]);ob.put(root,1,new,[int(a1)],rng)
        ks=list(ob.data[root]);self.assertGreaterEqual(len(ks),2)
        if len(ks)==2:
            ob.update(root,ks[0],16,32,0);ob.update(root,ks[1],0,32,0)
            picks=[ob.pick(root,True,0,rng) for _ in range(100)]
            self.assertGreater(sum(x[0]==ks[0] for x in picks),60)
        for k,path in [(k,v[0]) for k,v in ob.data[root].items()]:self.assertEqual(b.check(root,path),b.ST[k[1]])
    def test_full_empty_equals_baseline(self):
        r.setup('sokoban');p=b.Pol(42);q=b.Pol(42);rng=np.random.default_rng(4);roots=rng.choice(b.TRAIN,32);ss,aa,w=b.rollout(p,roots,roots.copy(),[[] for _ in roots],rng);mask=ss>=0;adv=rng.random(ss.shape).astype('f');p.learn(ss[mask],aa[mask],adv[mask]);r.learn_full(q,ss[mask],aa[mask],adv[mask],[],[],[]);self.assertEqual(p.digest(),q.digest())
    def test_fresh_terminal_only(self):
        r.setup('sliding');p=b.Pol(42);bank=r.Bank();r.phase(p,bank,42,0,8,'ordinary');t,_,_,_,ex=r.phase(p,bank,42,8,12,'adaptive-full');self.assertEqual(t.get('mixed_revival',0)+t.get('zero_revival',0)+t.get('all_revival',0),t.get('revival_groups',0));self.assertEqual(t['padded'],4*b.H*b.G*b.B)
        for root,depth,state,pr,su in ex:
            self.assertEqual(b.check(root,pr),b.ST[state]);self.assertTrue(b.GOAL[b.LOOKUP[b.check(root,pr+su)]]);self.assertLessEqual(len(pr+su),b.H)
if __name__=='__main__':unittest.main()
