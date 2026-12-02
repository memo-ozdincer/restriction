import unittest
import numpy as np
import torch
from run import *
class Tests(unittest.TestCase):
    def test_gen(self):
        rng=np.random.default_rng(6)
        for n,p in ((24,1),(24,4),(48,8),(96,16)):
            for _ in range(30):
                x,y=plant(rng,n,p);assert y==literal(x,p)[0]==exact(x,p)
            a,b,ya,yb,_=counterfactual_bank(rng,n,p,20)
            assert all(exact(x,p)==y and exact(z,p)==w and y!=w for x,z,y,w in zip(a,b,ya,yb))
        for p in range(1,5):iid_bank(rng,24,p,20)
    def test_gradient(self):
        m=Model();x=torch.randint(4,(2,24));p=torch.tensor([1,4]);z=m(x,p,6);assert z.shape==(2,6,4)
        F.cross_entropy(z[:,-1],torch.tensor([0,3])).backward();assert all(t.grad is not None and torch.isfinite(t.grad).all() for t in m.parameters());assert torch.equal(z,m(x,p,6,torch.zeros(5,2,24,D)))
if __name__=='__main__':unittest.main()
