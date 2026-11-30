import unittest
import train as t
class Test(unittest.TestCase):
 def test_select(self):
  b=t.OutcomeBank();q=[(10,[1,2]),(20,[1,2]),(30,[2,3,4])]
  b.update(1,10,2,0,16,32);b.update(1,20,2,0,0,32)
  self.assertGreater(b.score(1,10,2,0),b.score(1,20,2,0))
  rng=t.np.random.default_rng(4)
  picks=[b.select(1,q,1,10,rng) for _ in range(100)]
  self.assertTrue(set(picks)<={0,1})
  self.assertGreater(picks.count(0),picks.count(1))
  self.assertEqual(b.score(1,30,3,0),0)
  self.assertGreater(b.score(1,20,2,1000),b.score(1,20,2,0))
if __name__=='__main__':unittest.main()
