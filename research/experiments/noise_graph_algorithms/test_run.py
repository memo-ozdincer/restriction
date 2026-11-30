import unittest
import numpy as np
import run
class Tests(unittest.TestCase):
    def test_tasks(self):
        for d in run.DOMAINS:
            for n in (5,8,32):
                for kind in ('random','path'):
                    x,y,A,D=run.make(d,np.random.default_rng(1),n,kind,24)
                    self.assertEqual(len(y),24)
    def test_gradient(self):
        rng=np.random.default_rng(3);x,y,A,D=run.make('nearest',rng,6,'random',3);w=run.init(rng,3,4)
        p,ca=run.forward(w,x,A,4,cache=True);dl=p.copy();dl[np.arange(3),y]-=1;g=run.grad(w,ca,dl)
        for k in w:
            idx=tuple(0 for _ in w[k].shape);o=w[k][idx];h=.001
            w[k][idx]=o+h;plus=-np.log(run.forward(w,x,A,4)[0][np.arange(3),y]).sum()
            w[k][idx]=o-h;minus=-np.log(run.forward(w,x,A,4)[0][np.arange(3),y]).sum();w[k][idx]=o
            self.assertAlmostEqual(float(g[k][idx]),float((plus-minus)/(2*h)),delta=.001)
if __name__=='__main__':unittest.main()
