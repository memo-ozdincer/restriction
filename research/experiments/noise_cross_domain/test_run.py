import unittest
import numpy as np
import run

class Tests(unittest.TestCase):
    def test_verifier(self):
        for width in (1,5,8,16,32):
            for kind in ('random','balanced','propagate'):
                x,y=run.tasks(np.random.default_rng(1234),256,width,kind)
                self.assertTrue(np.array_equal(y,[run.scalar_verify(z) for z in x]))
                if kind=='propagate':
                    np.testing.assert_array_equal(x[:,1:,:2].sum(2),np.ones((256,width)))
                    np.testing.assert_array_equal(y,x[:,0,3])
    def test_balanced_no_label_leak(self):
        x,y=run.tasks(np.random.default_rng(42),1024,5)
        self.assertLess(abs(y.mean()-.5),.05)
        self.assertEqual(x.shape,(1024,6,4))
        self.assertTrue(np.all(x[:,1:,2:]==0))
    def test_locality(self):
        # All mixed pairs; carry-in opposite, exactly identical other observations.
        x=np.zeros((2,6,4),'f');x[:,0,2]=1;x[1,0,3]=1;x[:,1:,0]=1
        w=run.init(np.random.default_rng(12),5)
        for t in range(1,6):
            p,logits,_=run.forward(w,x,t)
            self.assertEqual(logits[0],logits[1])
        p,logits,_=run.forward(w,x,6)
        self.assertNotEqual(logits[0],logits[1])
    def test_bptt_finite_difference(self):
        rng=np.random.default_rng(28); w=run.init(rng,4)
        x,y=run.tasks(rng,3,3)
        eps=rng.normal(0,.1,(6,3,4,4)).astype('f')
        for z in (None,eps):
            p,logits,cache=run.forward(w,x,6,z,True)
            dl=np.array([.3,-.2,.4],'f');g=run.backward(w,cache,dl)
            for k,a in w.items():
                for idx in list(np.ndindex(a.shape))[:4]:
                    old=a[idx]; e=.002
                    a[idx]=old+e; plus=float(run.forward(w,x,6,z)[1]@dl)
                    a[idx]=old-e; minus=float(run.forward(w,x,6,z)[1]@dl);a[idx]=old
                    self.assertAlmostEqual(float(g[k][idx]),(plus-minus)/(2*e),delta=3e-5)
    def test_compute_and_paired_rng(self):
        x,y=run.tasks(np.random.default_rng(27),4,5);w=run.init(np.random.default_rng(33),8)
        streams=[]
        for mode in run.MODES:
            ar=np.random.default_rng(88); nr=np.random.default_rng(99)
            g,s=run.batch(w,x,y,4,mode,ar,nr)
            self.assertEqual(s['attempts'],16);self.assertEqual(s['forward_ticks'],288);self.assertEqual(s['backward_ticks'],96)
            streams.append((ar.random(),nr.random(),s['calibration_rms']))
        self.assertEqual(len(set(streams)),1)
    def test_terminal_success(self):
        x,y=run.tasks(np.random.default_rng(27),4,5);w=run.init(np.random.default_rng(33),8)
        g,s=run.batch(w,x,y,4,'fixed',np.random.default_rng(88),np.random.default_rng(99))
        pr=run.forward(w,np.repeat(x,4,axis=0),6)[0]
        action=(np.random.default_rng(88).random(16)<pr).astype(int)
        self.assertEqual(s['wins'],int(np.sum(action==np.repeat(y,4))))
if __name__=='__main__':unittest.main()
