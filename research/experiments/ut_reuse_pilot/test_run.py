import numpy as np, torch, unittest
import run
class Tests(unittest.TestCase):
    def test_oracle_and_order(self):
        for w in (1,2,4,16,32):
            x,y=run.tasks(np.random.default_rng(42),96,w);run.verify(x,y)
        x=np.array([[0,3,4],[0,4,3]]);self.assertEqual(run.oracle(x).tolist(),[2,1])
        a,b=run.order_pairs(16,16,3);self.assertTrue(np.all(run.oracle(a)!=run.oracle(b)))
    def test_model(self):
        m=run.Model();x=torch.tensor([[0,3,4],[1,4,3]])
        p=m(x,6);q=m(x,6,trace=True);self.assertEqual(tuple(q.shape),(6,2,3));torch.testing.assert_close(p,q[-1]);p.sum().backward();self.assertTrue(all(v.grad is not None for v in m.parameters()))
    def test_paired_step(self):
        h=[]
        import hashlib
        for _ in range(2):
            m,opt,tr,ar,hr,pr=run.make(100);cn=run.counts();hs=[hashlib.sha256(),hashlib.sha256()];run.step(m,opt,tr,ar,pr,cn,hs,6,1,False,'rl');h.append((run.digest(m,opt),cn,[z.hexdigest() for z in hs]))
        self.assertEqual(h[0],h[1])
if __name__=='__main__':
    torch.set_num_threads(1);unittest.main()
