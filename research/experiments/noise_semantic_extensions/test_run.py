import unittest,numpy as np,run
class Tests(unittest.TestCase):
 def test_semantics(self):
  for n in (4,8):
   r=run.qbf(np.random.default_rng(4),n);self.assertEqual(int(r[0][3][0]+r[1][3][0]),2)
  for k,D in ((3,4),(4,3),(8,2)):
   a=run.arity(np.random.default_rng(3),k,D,False);b=run.arity(np.random.default_rng(3),k,D,True);self.assertEqual(a[3][0],b[3][0])
  for n in (8,32):run.flow(np.random.default_rng(2),n)
  for k in ('ttt','connect3'):self.assertEqual(len(run.game(k,np.random.default_rng(1),3)),3)
if __name__=='__main__':unittest.main()
