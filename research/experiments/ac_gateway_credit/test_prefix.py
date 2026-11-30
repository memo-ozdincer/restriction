import unittest, copy, numpy as np
import run_prefix as r
class TestPrefix(unittest.TestCase):
    def test_no_prefix_reproduces(self):
        r.F=np.random.default_rng(0).integers(2,size=(12,100)).astype(np.uint8)
        r.T=np.tile(np.arange(12,dtype=np.int32),(12,1))
        p=r.Policy(82);q=copy.deepcopy(p)
        s=np.arange(12,dtype=np.int32);a=np.arange(12,dtype=np.int8)
        adv=np.arange(12,dtype=np.float32)-5
        e=np.array([],dtype=np.int32)
        assert p.train(s,a,adv)
        updated,norms=q.train_full(s,a,adv,e,e,e,True)
        assert updated and norms[1]==0 and norms[0]==norms[2]
        self.assertEqual(p.digest(),q.digest())
    def test_augmented_norm(self):
        r.F=np.random.default_rng(0).integers(2,size=(12,100)).astype(np.uint8)
        r.T=np.tile(np.arange(12,dtype=np.int32),(12,1))
        p=r.Policy(82);q=copy.deepcopy(p)
        s=np.arange(12,dtype=np.int32);a=np.arange(12,dtype=np.int8);adv=np.arange(12,dtype=np.float32)-5
        updated,norms=q.train_full(s,a,adv,s,a,np.ones(12,dtype=np.float32),True)
        assert updated
        self.assertNotEqual(norms[1],0)
        self.assertAlmostEqual(sum(np.square(x/.1).sum() for x in q.m)**.5,norms[0],places=6)
if __name__=='__main__':unittest.main()
