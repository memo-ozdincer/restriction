import unittest,numpy as np
import run
class Tests(unittest.TestCase):
 def test_noncommuting(self):
  # initial 0, cycle then swap differs from swap then cycle
  a=np.zeros((3,6),'f');a[0,3]=1;a[1,1]=1;a[2,2]=1
  b=a.copy();b[[1,2]]=b[[2,1]]
  self.assertEqual(run.verify(a),0);self.assertEqual(run.verify(b),2)
 def test_verifier(self):
  for width in (1,5,64):
   for kind in ('random','cycle','swap'):
    x,y=run.tasks(np.random.default_rng(3),128,width,kind);self.assertTrue(np.array_equal(y,[run.verify(z) for z in x]))
 def test_gradients(self):
  rng=np.random.default_rng(1);w=run.init(rng,4);x,y=run.tasks(rng,3,4);noise=rng.standard_normal((6,3,5,4),dtype='f')*.3
  p,l,ca=run.forward(w,x,6,noise,True);dl=rng.standard_normal(l.shape,dtype='f');g=run.backward(w,ca,dl)
  for k in w:
   a=w[k].flat;old=a[0].copy();eps=.001;a[0]=old+eps;f1=float(np.sum(run.forward(w,x,6,noise)[1]*dl));a[0]=old-eps;f2=float(np.sum(run.forward(w,x,6,noise)[1]*dl));a[0]=old
   self.assertAlmostEqual(float(g[k].flat[0]),(f1-f2)/2/eps,delta=.002)
 def test_paired_budget(self):
  w=run.init(np.random.default_rng(1),8);x,y=run.tasks(np.random.default_rng(2),8,5);counts=[];streams=[]
  for mode in run.MODES:
   a=np.random.default_rng(4);b=np.random.default_rng(5);_,c=run.batch(w,x,y,4,mode,a,b);counts.append((c['attempts'],c['forward_node_ticks'],c['backward_node_ticks']));streams.append((a.bit_generator.state,b.bit_generator.state))
  self.assertEqual(len(set(counts)),1);self.assertTrue(all(s==streams[0] for s in streams))
 def test_locality(self):
  w=run.init(np.random.default_rng(1),8);x,y=run.tasks(np.random.default_rng(2),2,8);x[1]=x[0];x[1,0,3:]=np.roll(x[0,0,3:],1)
  self.assertEqual(run.forward(w,x,8)[1][0].tolist(),run.forward(w,x,8)[1][1].tolist())
if __name__=='__main__':unittest.main()
