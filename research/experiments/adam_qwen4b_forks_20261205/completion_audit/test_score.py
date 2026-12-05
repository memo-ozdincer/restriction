import unittest
import numpy as np
import score


class AuditTest(unittest.TestCase):
    def setUp(self):
        self.n=score.BOOT
        score.BOOT=200
    def tearDown(self):
        score.BOOT=self.n
    def test_false_selection(self):
        a=np.zeros((4,2,128))
        for f in range(4):
            a[f,f%2,:]=1
        r=score.selection_audit(a,1-a)
        self.assertEqual(r["gain"],-.5)
        self.assertEqual(r["same_bank_oracle_gain"],.5)
    def test_complements(self):
        x=np.zeros((2,8,128),dtype=bool)
        x[0,:,:64]=True
        x[1,:,64:]=True
        r,_,_=score.specialization(x)
        self.assertTrue(r["passed"])
        self.assertEqual(r["point"][-1],1.)
    def test_same_policy(self):
        x=np.zeros((2,8,128),dtype=bool)
        x[:,:,::2]=True
        self.assertFalse(score.specialization(x)[0]["passed"])
    def test_uniform_advantage(self):
        x=np.zeros((2,8,128),dtype=bool)
        x[0]=True
        self.assertFalse(score.specialization(x)[0]["passed"])
    def test_direction_fails_to_repeat(self):
        x=np.zeros((2,8,128),dtype=bool)
        x[0,:4,:64]=x[1,:4,64:]=True
        x[1,4:,:64]=x[0,4:,64:]=True
        self.assertFalse(score.specialization(x)[0]["passed"])
