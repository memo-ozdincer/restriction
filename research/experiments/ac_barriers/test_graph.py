import unittest, numpy as np
from graph import *
class TestGraph(unittest.TestCase):
    def test_native_inverse(self):
        for p in [ROOT,(b'xxy',b'xyX'),(b'XXY',b'yxx')]:
            for i in range(A):
                q=action(p,i)
                self.assertEqual(action(q,i^1),p)
                self.assertEqual(replay(p,[i],100),q)
    def test_raw_bfs(self):
        st,t,l=graph(5)
        d=distances(t,0)
        for i,p in enumerate(st):
            self.assertEqual(replay(p,path(t,d,i),5),ROOT)
    def test_signed_goal(self):
        st,t,l=graph(5)
        g=np.flatnonzero(l==2)
        self.assertEqual(len(g),4)
        self.assertTrue(all(st[i][0].lower()!=st[i][1].lower() for i in g))
if __name__=='__main__':unittest.main()
