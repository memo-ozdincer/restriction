import unittest, numpy as np
from run import adjust_advantage
class TestCredit(unittest.TestCase):
    def test_masks(self):
        ret=np.array([[0,1,1,1,0,0,0,0],[0,0,1,1,0,0,0,0]],np.float32)
        adv=ret.copy()
        for i in (0,4):
            adv[:,i:i+4]-=ret[:,i:i+4].mean(axis=1,keepdims=True)
        active=np.ones_like(ret,dtype=bool)
        active[1,1]=False
        self.assertTrue(np.array_equal(adjust_advantage(adv.copy(),ret,active,'ordinary',2,4),adv))
        z=adjust_advantage(adv.copy(),ret,active,'std',2,4)
        np.testing.assert_allclose(z[:,:4],adv[:,:4]/np.sqrt(np.array([[.75*.25],[.25]],np.float32)))
        self.assertTrue(np.all(z[:,4:]==0))
        self.assertTrue(np.array_equal(adjust_advantage(adv.copy(),ret,active,'positive',2,4),np.maximum(adv,0)))
        z=adjust_advantage(adv.copy(),ret,active,'episode',2,4)
        np.testing.assert_allclose(z,adv*active.sum(0).mean()/active.sum(0))
if __name__=='__main__': unittest.main()
