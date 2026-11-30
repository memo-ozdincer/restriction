import unittest,numpy as np
import run,baseline as b
class Tests(unittest.TestCase):
 def test_rollout(self):
  t=np.array([[1,1],[1,0]]);ch=b.tree(D=3);x,y=b.tasks(t,np.random.default_rng(1),8,ch,True);w=b.init(t,np.random.default_rng(2),4);z=run.truth(t,ch,x,y);reg,end,_,h=run.rollout(w,x,ch,z,12,6)
  p,_=b.forward(w,x,ch,6);np.testing.assert_allclose(reg['p_true'],p[np.arange(len(y)),y],atol=1e-6)
  p,_=b.forward(w,x,ch,12);np.testing.assert_allclose(end['p_true'],p[np.arange(len(y)),y],atol=1e-6)
 def test_primitive(self):
  t=np.array([[0,1,2],[1,2,0],[2,0,1]]);w=b.init(t,np.random.default_rng(1),2);r=run.primitive(t,w);self.assertEqual(r['n'],9);self.assertEqual(r['truth'],t.tolist())
 def test_fork(self):
  import copy
  t=np.array([[0,1,2],[1,2,0],[2,0,1]]);s=run.params(t,1);run.train(t,s,1,2,False);a=copy.deepcopy(s);z=copy.deepcopy(s);q=run.train(t,a,3,4,False);r=run.train(t,z,3,4,True);self.assertEqual(q['task_sha256'],r['task_sha256']);self.assertEqual(q['draw_sha256'],r['draw_sha256']);self.assertEqual(q['forward_node_ticks'],r['forward_node_ticks'])
if __name__=='__main__':unittest.main()
