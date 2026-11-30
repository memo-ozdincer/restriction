import unittest,numpy as np
import base,run
class Tests(unittest.TestCase):
 def test_masked_grad(self):
    rng=np.random.default_rng(8);x,A,_,G=base.make_train(rng,8,2,2);w=base.init(rng,3);alive=np.ones(x.shape[:2],bool);alive[:,-1]=False;y,M=run.obs_graph(A,x,alive);eps=.3*rng.standard_normal((3,*x.shape[:2],3),dtype='f');p,ca,active=run.masked(w,y,M,alive,3,eps,True);assert np.all(p[:,-1]==0)
    act=np.zeros(len(x),int);dl=p.copy();dl[np.arange(len(x)),act]-=1;g=base.backward(w,ca,dl)
    def loss():
      p,_,_=run.masked(w,y,M,alive,3,eps);return -np.log(p[:,0]).sum()
    for k in w:
      ix=tuple(0 for _ in w[k].shape);old=w[k][ix];delta=.002;w[k][ix]=old+delta;a=loss();w[k][ix]=old-delta;b=loss();w[k][ix]=old;self.assertAlmostEqual(float(g[k][ix]),float((a-b)/(2*delta)),delta=.004)
 def test_legal(self):
    rng=np.random.default_rng(4);x,A,_,G=base.make_train(rng,20,4,2);alive=np.ones(x.shape[:2],bool);selected=np.zeros_like(alive)
    for t in range(10):
      active=alive.any(1);run.choose(A,alive,selected,alive.argmax(1),active)
    assert not alive.any()
    for j,(_,e) in enumerate(G):assert base.verify(selected[j*2:j*2+2],e,'mis')[1].all()
if __name__=='__main__':unittest.main()
