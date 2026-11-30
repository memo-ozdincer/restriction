import unittest
import numpy as np
import run,baseline as b
class Tests(unittest.TestCase):
 def test_aux_finite_diff(self):
  for tab in [np.array([[0,1],[1,0]]),np.array([[0,1],[0,0]])]:
   rng=np.random.default_rng(73);ch=b.tree(D=2);x,y=b.tasks(tab,rng,4,ch);w=b.init(tab,rng,3);eps=rng.standard_normal((6,len(x),len(ch),3),dtype='f');p,ca=b.forward(w,x,ch,6,None,True)
   for mode in ('temporal','jacobian','consistency'):
    # consistency semigradient uses detached original prev & target, so
    # compare a pure local perturbation loss at fixed ca.
    g,loss,_,_=run.reg_grad(w,ca,eps,mode)
    def fun(w):
     if mode=='consistency':return run.reg_grad(w,ca,eps,mode)[1]
     _,c=b.forward(w,x,ch,6,None,True);return run.reg_grad(w,c,eps,mode)[1]
    for k in w:
     for z in np.ndindex(w[k].shape):
      orig=w[k][z];dx=1e-3;w[k][z]=orig+dx;v1=fun(w);w[k][z]=orig-dx;v2=fun(w);w[k][z]=orig
      np.testing.assert_allclose(g[k][z],(v1-v2)/(2*dx),atol=8e-5,rtol=.05)
if __name__=='__main__':unittest.main()
