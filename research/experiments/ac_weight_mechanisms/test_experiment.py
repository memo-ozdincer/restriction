import unittest,numpy as np
import experiment as e

class WeightNoiseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): e.init()
    def test_nullspace_and_kl(self):
        p=e.load(45,'ordinary'); s,ind,_,_=e.select_protection(p,555,16); U,J,val=e.basis(p,s); z=np.random.default_rng(42).normal(size=e.P)
        a=e.direction(U,z,'null');b=e.direction(U,z,'iso');c=e.direction(U,z,'row');self.assertLess(np.linalg.norm(U.T@a),1e-6);self.assertAlmostEqual(np.linalg.norm(a),1);self.assertAlmostEqual(np.linalg.norm(b),1);self.assertAlmostEqual(np.linalg.norm(c),1)
        self.assertLess(np.linalg.norm(J@a),np.linalg.norm(J@b)*.01)
        self.assertLess(e.kl(p,e.shifted(p,a),s).mean(),e.kl(p,e.shifted(p,b),s).mean())
    def test_actual_weights_gradient(self):
        p=e.load(45,'ordinary');q=e.shifted(p,np.random.default_rng(9).normal(size=e.P)*.1)
        # Pick a legal state-action pair with non-saturated probability.
        s=np.array([t['root'] for t in e.r.BANK if t['split']=='train'],np.int32); probs=q.probs(s);i,j=np.unravel_index(np.argmin(abs(probs-.5)),probs.shape); ss=s[i:i+1]; aa=np.array([j]);adv=np.ones(1,np.float32)
        g=e.flat(e.gradient(q,ss,aa,adv,1));z=np.random.default_rng(3).normal(size=e.P);z/=np.linalg.norm(z);h=.01
        f=lambda x:float(np.log(x.probs(ss)[0,j])); fd=(f(e.shifted(q,h*z))-f(e.shifted(q,-h*z)))/(2*h)
        self.assertAlmostEqual(fd,float(g@z),places=3)
if __name__=='__main__':unittest.main()
