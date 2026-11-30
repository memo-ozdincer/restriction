import unittest,numpy as np
import trajectory as t
import baseline as b
class Tests(unittest.TestCase):
 def test_gradient(self):
  rng=np.random.default_rng(17);tab=np.array([[0,1],[0,0]]);ch=b.tree(D=2);x,y=b.tasks(tab,rng,4,ch);w=b.init(tab,rng,3);eps=rng.standard_normal((6,len(x),len(ch),3),dtype='f');_,ca=b.forward(w,x,ch,6,None,True);g,loss,_,_=t.reg_grad(w,ca,eps,'trajectory')
  for k in w:
   for ix in np.ndindex(w[k].shape):
    a=w[k][ix];delta=.001;w[k][ix]=a+delta;v=t.reg_grad(w,ca,eps,'trajectory')[1];w[k][ix]=a-delta;z=t.reg_grad(w,ca,eps,'trajectory')[1];w[k][ix]=a
    np.testing.assert_allclose(g[k][ix],(v-z)/(2*delta),atol=8e-5,rtol=.05)
if __name__=='__main__':unittest.main()
