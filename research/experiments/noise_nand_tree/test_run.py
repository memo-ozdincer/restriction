import unittest,numpy as np
import run
class Tests(unittest.TestCase):
 def test_truth(self):
  for kind,depths in [('full',(1,2,3,8)),('skew',(2,8,32))]:
   for depth in depths:
    x,y,ch=run.tasks(np.random.default_rng(42),32,depth,kind);self.assertTrue(np.array_equal(y,[run.verify(row,ch) for row in x]))
 def test_nand(self):
  ch=run.topology(1,'full');b=np.array([[0,0,0],[0,0,1],[0,1,0],[0,1,1]])
  self.assertTrue(np.array_equal(run.truth(b,ch),[1,1,1,0]))
 def test_gradients(self):
  rr=np.random.default_rng(1);w=run.init(rr,4);x,y,ch=run.tasks(rr,3,2,'full');noise=rr.standard_normal((6,3,len(ch),4),dtype='f')*.3;p,l,ca=run.forward(w,x,ch,6,noise,True);dl=rr.standard_normal(l.shape,dtype='f');g=run.backward(w,ca,dl)
  for k in w:
   a=w[k].flat;old=a[0].copy();eps=.001;a[0]=old+eps;f1=float(np.sum(run.forward(w,x,ch,6,noise)[1]*dl));a[0]=old-eps;f2=float(np.sum(run.forward(w,x,ch,6,noise)[1]*dl));a[0]=old;self.assertAlmostEqual(float(g[k].flat[0]),(f1-f2)/2/eps,delta=.002)
 def test_paired_budget(self):
  w=run.init(np.random.default_rng(1),8);x,y,ch=run.tasks(np.random.default_rng(2),8,3,'full');counts=[];streams=[]
  for mode in run.MODES:
   a=np.random.default_rng(4);b=np.random.default_rng(5);_,c=run.batch(w,x,y,ch,4,mode,a,b);counts.append((c['attempts'],c['forward_node_ticks'],c['backward_node_ticks']));streams.append((a.bit_generator.state,b.bit_generator.state))
  self.assertEqual(len(set(counts)),1);self.assertTrue(all(s==streams[0] for s in streams))
 def test_locality(self):
  w=run.init(np.random.default_rng(1),8);x,y,ch=run.tasks(np.random.default_rng(2),2,8,'full');self.assertEqual(run.forward(w,x,ch,8)[1][0],run.forward(w,x,ch,8)[1][1])
if __name__=='__main__':unittest.main()
