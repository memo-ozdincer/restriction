import unittest
import numpy as np
import run

class TestPuzzle(unittest.TestCase):
    def test_replay_all_leaves(self):
        for seed in range(10):
            b=run.make_board(np.random.default_rng(seed),3,1,3)
            hits=[]
            def rec(j,trace):
                if j in b.options:
                    for p in b.options[j]:rec(p[-1],trace+p)
                else:hits.append(run.explicit_replay(b,trace))
            rec(b.root,[])
            self.assertEqual(len(hits),8);self.assertEqual(sum(hits),1)
    def test_exact_correct_actions(self):
        b=run.make_board(np.random.default_rng(2),3,1,3);j=b.root;trace=[]
        for _ in range(3):
            p=b.options[j][run.true_next(b,j)];trace+=p;j=p[-1]
        self.assertTrue(run.explicit_replay(b,trace))
    def test_schedule(self):
        for mode in run.MODES:
            s=run.tick_schedule(np.random.default_rng(43),96,mode)
            self.assertEqual(s.sum(),576);self.assertGreaterEqual(s.min(),2);self.assertLessEqual(s.max(),10)
    def test_gradient(self):
        rng=np.random.default_rng(88);P=run.init_params(rng,4);bs=run.bank(88,2,2,1,2)
        nb,mask,x=run.pack(bs);pos=np.array([b.root for b in bs]);ca=np.array([[p[0] for p in b.options[b.root]] for b in bs])
        dl=np.array([[.4,-.4],[.2,-.2]],'f');ticks=np.array([2,4])
        def calc():
            _,h,c,_,_=run.forward(P,nb,mask,x,pos,ca,ticks,6,np.random.default_rng(9))
            logits=h[np.arange(2)[:,None],ca]@P['out'];return float((logits*dl).sum()),c
        _,c=calc();g=run.backward(P,c,dl)
        for k,w in P.items():
            for ii in list(np.ndindex(w.shape))[:4]:
                old=float(w[ii]);eps=.001
                w[ii]=old+eps;up,_=calc();w[ii]=old-eps;down,_=calc();w[ii]=old
                self.assertAlmostEqual(float(g[k][ii]),(up-down)/(2*eps),delta=.0003)
    def test_all_arms_exact_budget_and_verified(self):
        P=run.init_params(np.random.default_rng(2),4);bs=run.bank(9,3,2,1,2)
        for mode in run.MODES:
            g,c=run.weighted_training_batch(P,bs,4,np.random.default_rng(9),np.random.default_rng(2),mode)
            self.assertEqual(c['attempts'],12);self.assertEqual(c['active_ticks'],144);self.assertEqual(c['padded_ticks'],240)
            self.assertTrue(all(np.isfinite(z).all() for z in g.values()))
    def test_locality_bound_long_scale(self):
        P=run.init_params(np.random.default_rng(2),4);b=run.bank(9,1,2,4,6)[0]
        bs=[run.Board(b.adj,b.root,t,b.options,b.leaves,b.depth) for t in b.leaves]
        nb,mask,x=run.pack(bs);B=len(bs);pos=np.full(B,b.root);candidates=np.array([[p[0] for p in b.options[b.root]]]*B)
        p,_,_,_,_=run.forward(P,nb,mask,x,pos,candidates,np.full(B,6),6,np.random.default_rng(1),cache=False)
        np.testing.assert_array_equal(p,np.broadcast_to(p[0],p.shape))
    def test_position_renaming_invariant(self):
        P=run.init_params(np.random.default_rng(2),4);b=run.bank(9,1,2,1,2)[0];perm=np.random.default_rng(7).permutation(len(b.adj))
        adj=[None]*len(b.adj)
        for j,neigh in enumerate(b.adj):adj[perm[j]]=[int(perm[k]) for k in neigh]
        b2=run.Board(adj,int(perm[b.root]),int(perm[b.target]),{int(perm[j]):[[int(perm[k]) for k in p] for p in opts] for j,opts in b.options.items()},tuple(int(perm[j]) for j in b.leaves),b.depth)
        x=run.evaluate(P,[b],6);y=run.evaluate(P,[b2],6)
        self.assertAlmostEqual(x['exact_mean_success'],y['exact_mean_success'],places=6)

if __name__=='__main__':unittest.main()
