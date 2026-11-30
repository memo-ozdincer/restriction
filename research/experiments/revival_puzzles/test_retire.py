import unittest,numpy as np
import retire as t
import run as r
import base as b
class Tests(unittest.TestCase):
    def test_retirement(self):
        r.setup('sliding');root=int(b.TRAIN[0]);a=int(np.flatnonzero(b.T[root]>=0)[0]);z=int(b.T[root,a]);q=t.RetiringBank();rng=np.random.default_rng(2);q.put(root,1,z,[a],rng);k,_,_=q.pick(root,True,0,rng);q.update(root,k,0,32,0);self.assertIsNotNone(q.pick(root,True,1,rng));q.update(root,k,1,32,1);self.assertIsNone(q.pick(root,True,2,rng));q.put(root,1,z,[a],rng);self.assertIsNone(q.pick(root,True,3,rng));self.assertEqual(q.events[(root,*k)],[0,1,2,64,1])
if __name__=='__main__':unittest.main()
