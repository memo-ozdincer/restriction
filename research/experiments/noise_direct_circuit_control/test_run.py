import unittest,numpy as np,run
class Tests(unittest.TestCase):
 def test_grad(self):
  ch,o,x,y,D,_=run.scale.bank('mul',2,'carrysave','none',2,17);w=run.nand.init(np.random.default_rng(3),4);eps=np.random.default_rng(4).normal(0,.3,(6,len(x),len(ch),4)).astype('f');p,ca=run.forward(w,x,ch,o,6,True,eps);g=run.backward(w,ca,p-y)
  def loss():
   z=run.forward(w,x,ch,o,6,False,eps)[0];return -np.log(np.where(y,z,1-z)).sum()
  for k in w:
   ix=tuple(0 for _ in w[k].shape);old=w[k][ix];h=.001;w[k][ix]=old+h;a=loss();w[k][ix]=old-h;b=loss();w[k][ix]=old
   self.assertAlmostEqual(float(g[k][ix]),float((a-b)/(2*h)),delta=.003)
if __name__=='__main__':unittest.main()
