import unittest
import numpy as np
from run import *

class PuzzleTests(unittest.TestCase):
    def test_split(self):
        self.assertEqual(len(TRAIN)+len(TEST),24)
        self.assertTrue(set(map(tuple,TRAIN)).isdisjoint(set(map(tuple,TEST))))
        self.assertEqual(len(TRAIN),12); self.assertEqual(len(TEST),12)
        for side in (TRAIN,TEST):
            marg=(side[:,:,None]==np.arange(N)).mean(0)
            self.assertTrue(np.all(marg==.25))
            for a in range(N):
                for b in range(a+1,N):
                    ordered=np.bincount(side[:,a]*N+side[:,b],minlength=N*N).reshape(N,N)
                    self.assertTrue(np.array_equal(ordered,np.ones((N,N),int)-np.eye(N,dtype=int)))
    def test_branch(self):
        x=sample_tasks(TRAIN,16,np.random.default_rng(9),True)
        for a in x[1:]: self.assertTrue(np.all(a[:,:CUT]==np.repeat(a[::G,:CUT],G,0)))
        self.assertTrue(np.all(x[0]==np.repeat(x[0][::G],G,0)))
        self.assertFalse(np.all(x[1][:,CUT:]==np.repeat(x[1][::G,CUT:],G,0)))
    def test_native_verifier_equivalent(self):
        r=np.random.default_rng(9)
        m,t,o,u=sample_tasks(TEST,64,r,False)
        for i in range(len(m)):
            slots=r.integers(N,size=T)
            ids=o[i,np.arange(T),slots]
            self.assertEqual(scalar_verify(m[i],t[i],o[i],slots,'slot'),scalar_verify(m[i],t[i],o[i],ids,'identity'))
    def test_event_lossless(self):
        t=np.array([2]); o=np.array([[3,1,2,0]]); a=np.array([1]); y=np.array([0])
        x=event(t,o,a,y); z=event(t,o,o[0,a],y)
        self.assertTrue(np.array_equal(x,z)) # this order has same action index 1 and label 1
        for i in range(N):
            self.assertEqual(np.where(o[0]==o[0,i])[0][0],i)
    def test_rollout(self):
        w=init(np.random.default_rng(8),16)
        for v,s in MODES:
            branch=s=='branch'
            tasks=sample_tasks(TRAIN,16,np.random.default_rng(42),branch)
            stats,g=rollout(w,tasks,v,grad=True,verify=True,branch=branch)
            self.assertEqual(stats['primitive_transition_slots'],16*T)
            self.assertEqual(stats['fresh_action_proposals'],16*T-(16-16//G)*CUT if branch else 16*T)
            self.assertTrue(all(np.isfinite(x).all() for x in g.values()))
    def test_binding(self):
        w=init(np.random.default_rng(8),16)
        for k in w: w[k].fill(0)
        for v in ('slot','identity'):
            z=binding_probe(w,v,per_pair=8)
            self.assertAlmostEqual(z['matching'],.25)
            self.assertAlmostEqual(z['mismatching'],.25)
            self.assertAlmostEqual(z['selective_delta'],0)
            self.assertAlmostEqual(z['exact_no_history_train_score'],.25)
            self.assertAlmostEqual(z['exact_no_history_heldout_score'],.25)
    def test_coverage(self):
        w=init(np.random.default_rng(8),16)
        for k in w: w[k].fill(0)
        w['b2'][0]=100
        tasks=sample_tasks(TEST,16,np.random.default_rng(42),False)
        z=rollout(w,tasks,'identity',verify=True)
        self.assertEqual(z['label_counts'],[16*T,0,0,0])
        self.assertAlmostEqual(z['mean_unique_labels'],1)
        self.assertEqual(z['all_labels_observed'],0)
    def test_lookup(self):
        tasks=sample_tasks(TRAIN,512,np.random.default_rng(7),False)
        stats=lookup_reference(tasks)
        self.assertGreater(stats['late'],.6)
        self.assertGreater(stats['late'],stats['early'])

if __name__=='__main__': unittest.main()
