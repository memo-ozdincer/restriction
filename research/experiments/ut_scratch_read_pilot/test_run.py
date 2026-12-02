import unittest, torch,numpy as np
from run import *
class Tests(unittest.TestCase):
    def test_oracle(self):
        x=np.array([[0,3,4],[0,4,3]]);self.assertEqual(oracle(x).tolist(),[2,1])
    def test_forward(self):
        x=torch.tensor([[0,3,4],[1,4,3]])
        for hard in (True,False):
            m=ReadController();v,lp=m(x,6,hard,torch.rand(6,2));z,ad=m(x,6,hard,trace=True)
            self.assertEqual(tuple(v.shape),(2,3));self.assertEqual(tuple(z.shape),(6,2,3));self.assertEqual(tuple(ad.shape),(6,2))
            self.assertTrue(bool(((ad>=-1e-6)&(ad<=2+1e-6)).all()))
            (v.sum()+lp.sum()).backward();self.assertTrue(all(p.grad is not None for p in m.parameters()))
    def test_paired(self):
        import hashlib
        rec=[]
        for _ in range(2):
            m,opt,tr,ar,rr=setup(100);c=counts();h=[hashlib.sha256() for _ in range(3)];step(m,opt,tr,ar,rr,c,h,1,True)
            rec.append((digest(m,opt),c,[z.hexdigest() for z in h]))
        self.assertEqual(rec[0],rec[1])
if __name__=='__main__':
    torch.set_num_threads(1);unittest.main()
