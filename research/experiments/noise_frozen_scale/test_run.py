import unittest,numpy as np,run
class Tests(unittest.TestCase):
 def test_oracles(self):
  for k,n,s in [('add',8,'prefix'),('add',8,'ripple'),('mul',4,'carrysave'),('mul',4,'school'),('pop',16,'prefix'),('sort',16,'bitonic'),('mod',8,'prefix'),('select',16,'mux'),('dag',100,'10-4-0')]:
   for t in ('none','permute','double','junk'):
    ch,o,x,y,D,m=run.bank(k,n,s,t,16,11)
 def test_equivalence(self):
  a=run.bank('add',8,'prefix','none',16,11);b=run.bank('add',8,'ripple','none',16,11)
  self.assertEqual(a[-1]['input_output_sha256'],b[-1]['input_output_sha256'])
if __name__=='__main__':unittest.main()
