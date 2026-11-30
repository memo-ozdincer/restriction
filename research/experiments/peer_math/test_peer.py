import unittest,numpy as np,env
class Tests(unittest.TestCase):
 def test_graph(self):
  for k in ('linear4','perm3'):
   st,T,d,F=env.graph(k);self.assertEqual(st[0],env.root(k))
   rng=np.random.default_rng(42)
   for i,a in zip(rng.integers(len(st),size=1000),rng.integers(12,size=1000)):
    self.assertEqual(env.replay(k,st[i],[a]),st[T[i,a]])
    self.assertLessEqual(abs(d[i]-d[T[i,a]]),1)
   for x in rng.integers(len(st),size=100):
    i=x;seq=[]
    while d[i]:
     a=int(np.flatnonzero(d[T[i]]==d[i]-1)[0]);seq.append(a);i=T[i,a]
    self.assertEqual(env.replay(k,st[x],seq),st[0])
if __name__=='__main__':unittest.main()
