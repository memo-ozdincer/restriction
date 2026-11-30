import unittest
import numpy as np
import run
class Tests(unittest.TestCase):
    def test_ops(self):
        for d,(C,K,_) in run.DOMAINS.items():
            for k in range(K):
                for a in range(C):
                    for b in range(C):
                        self.assertEqual(run.op(d,k,a,b),run.scalar(d,k,a,b))
    def test_gradient(self):
        for d in ('mixed','functions'):
            rng=np.random.default_rng(3);ch=run.tree(depth=2);x,y=run.tasks(d,rng,3,ch);w=run.init(d,rng,4)
            p,ca=run.forward(w,x,ch,4,cache=True);dl=p.copy();dl[np.arange(3),y]-=1;g=run.grad(w,ca,dl)
            for k in w:
                idx=tuple(0 for _ in w[k].shape);o=w[k][idx];h=.001
                w[k][idx]=o+h;plus=-np.log(run.forward(w,x,ch,4)[0][np.arange(3),y]).sum()
                w[k][idx]=o-h;minus=-np.log(run.forward(w,x,ch,4)[0][np.arange(3),y]).sum();w[k][idx]=o
                self.assertAlmostEqual(float(g[k][idx]),float((plus-minus)/(2*h)),delta=.001)
    def test_tasks(self):
        for d in run.DOMAINS:
            for D in (1,2,3):
                x,y=run.tasks(d,np.random.default_rng(2),24,run.tree(depth=D))
                self.assertEqual(len(y),24)
if __name__=='__main__':unittest.main()
