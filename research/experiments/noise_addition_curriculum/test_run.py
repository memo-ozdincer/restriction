import unittest
import numpy as np
import run
class Tests(unittest.TestCase):
    def test_integer_verifier(self):
        for width in (1,5,16,32):
            for kind in ('balanced','random','propagate'):
                x,y=run.tasks(np.random.default_rng(12),128,width,kind)
                self.assertTrue(all(run.verify(a,b) for a,b in zip(x,y)))
                wrong=y.copy();wrong[:,0]^=1
                self.assertFalse(any(run.verify(a,b) for a,b in zip(x,wrong)))
    def test_causal(self):
        x=np.zeros((2,6,4),'f');x[:,0,2]=1;x[1,0,3]=1;x[:,1:,0]=1
        w=run.init(np.random.default_rng(7),4)
        for t in range(1,6):
            _,z,_=run.forward(w,x,t);np.testing.assert_array_equal(z[0,t-1:],z[1,t-1:])
        _,z,_=run.forward(w,x,6);self.assertNotEqual(z[0,-1],z[1,-1])
    def test_noisy_grad(self):
        rng=np.random.default_rng(42);w=run.init(rng,4);x,y=run.tasks(rng,3,3)
        eps=rng.normal(0,.3,(6,3,4,4)).astype('f');dl=rng.normal(size=y.shape).astype('f')
        for noise in (None,eps):
            p,z,ca=run.forward(w,x,6,noise,True);g=run.backward(w,ca,dl)
            for k,a in w.items():
                for ix in list(np.ndindex(a.shape))[:4]:
                    old=a[ix];s=.003;a[ix]=old+s
                    f=lambda:float((run.forward(w,x,6,noise)[1]*dl).sum())
                    plus=f();a[ix]=old-s;minus=f();a[ix]=old
                    self.assertAlmostEqual(float(g[k][ix]),(plus-minus)/(2*s),delta=1e-4)
    def test_paired_compute(self):
        x,y=run.tasks(np.random.default_rng(7),5,5);w=run.init(np.random.default_rng(6),4);streams=[]
        for mode in run.MODES:
            a=np.random.default_rng(9);n=np.random.default_rng(10);_,s=run.batch(w,x,y,4,mode,a,n)
            self.assertEqual(s['attempts'],20);self.assertEqual(s['forward_ticks'],360);self.assertEqual(s['backward_ticks'],120)
            streams.append((a.random(),n.random(),s['sum_noise_rms'],s['carry_noise_rms']))
        self.assertEqual(len(set(streams)),1)
    def test_joint_terminal(self):
        x,y=run.tasks(np.random.default_rng(7),5,5);w=run.init(np.random.default_rng(6),4)
        _,s=run.batch(w,x,y,4,'fixed',np.random.default_rng(9),np.random.default_rng(10))
        p,_,_=run.forward(w,np.repeat(x,4,axis=0),6)
        a=(np.random.default_rng(9).random(p.shape)<p).astype(int)
        self.assertEqual(s['wins'],int(np.all(a==np.repeat(y,4,axis=0),axis=1).sum()))
    def test_word_product(self):
        seed=42;w=run.init(np.random.default_rng(6),4);x,y=run.tasks(np.random.default_rng(seed),32,5)
        p,_,_=run.forward(w,x,6);q=np.where(y,p,1-p)
        ev=run.evaluate(w,5,'balanced',[6],32,seed)['6']
        self.assertAlmostEqual(ev['exact'],np.prod(q.astype(float),1).mean(),delta=1e-7)
        self.assertLessEqual(ev['exact'],ev['mean_bit_accuracy'])
if __name__=='__main__':unittest.main()
