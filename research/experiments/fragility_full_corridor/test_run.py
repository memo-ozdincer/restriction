import unittest,copy
import numpy as np
import run
import corridor as c
class Tests(unittest.TestCase):
    def test_original_exact(self):
        P=c.init_params(np.random.default_rng(42),12)
        boards=c.bank(900,8,2,1,2)
        for mode in ('fixed','hidden_noise'):
            a,b=np.random.default_rng(3),np.random.default_rng(4)
            x,y=copy.deepcopy((a,b))
            g,old=c.weighted_training_batch(P,boards,4,a,b,mode)
            h,new=run.batch(P,boards,4,x,y,mode,6,10)
            self.assertTrue(all(np.array_equal(g[k],h[k]) for k in g))
            self.assertTrue(all(old[k]==new[k] for k in old))
            self.assertEqual(a.bit_generator.state,x.bit_generator.state)
            self.assertEqual(b.bit_generator.state,y.bit_generator.state)
    def test_cost(self):
        P=c.init_params(np.random.default_rng(42),12);boards=c.bank(10,5,2,4,6)
        _,co=run.batch(P,boards,4,np.random.default_rng(7),np.random.default_rng(8),'fixed',18,18)
        self.assertEqual(co['forward_node_ticks'],run.cost(boards,4,18,18))
        self.assertEqual(co['forward_node_ticks'],co['backward_node_ticks'])
        self.assertLessEqual(co['active_node_ticks'],co['forward_node_ticks'])
        self.assertEqual(co['attempts'],20)
    def test_zero_coast(self):
        P=c.init_params(np.random.default_rng(42),12);m={k:np.zeros_like(z) for k,z in P.items()}
        r=run.fragility(P,m,copy.deepcopy(m),600,run.banks(4),42,'coast',2,4,4)
        self.assertEqual(r['records'][-1]['drift'],0)
        self.assertEqual(r['records'][-1]['attempts'],0)
    def test_replay(self):
        for b in c.bank(18,6,2,4,6):
            for leaf in b.leaves:
                q=[(b.root,[])];trace=None
                while q:
                    j,path=q.pop()
                    if j==leaf:trace=path;break
                    for n in b.adj[j]:
                        if n!=b.root and n not in path:q.append((n,path+[n]))
                self.assertEqual(c.explicit_replay(b,trace),leaf==b.target)
if __name__=='__main__':unittest.main()
