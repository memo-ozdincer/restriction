import unittest,numpy as np,run
class Tests(unittest.TestCase):
 def test_tables(self):
  for i in range(108):
   t,f=run.table(i);p=run.props(t)
   self.assertTrue((t>=0).all() and (t<len(t)).all())
   if f in ('comm','idem'):self.assertTrue(p['commutative'])
   if f=='idem':self.assertEqual(p['idempotence'],1)
   if f in ('add','multiply','min'):self.assertEqual(p['associativity'],1)
   x,y=run.tasks(t,np.random.default_rng(1),3,run.tree(D=3),True)
 def test_gradient(self):
  for i in (0,6):
   t,_=run.table(i);rng=np.random.default_rng(3);ch=run.tree(D=2);x,y=run.tasks(t,rng,3,ch);w=run.init(t,rng,4);p,ca=run.forward(w,x,ch,4,cache=True);dl=p.copy();dl[np.arange(3),y]-=1;g=run.grad(w,ca,dl)
   for k in w:
    idx=tuple(0 for _ in w[k].shape);o=w[k][idx];h=.001
    w[k][idx]=o+h;plus=-np.log(run.forward(w,x,ch,4)[0][np.arange(3),y]).sum()
    w[k][idx]=o-h;minus=-np.log(run.forward(w,x,ch,4)[0][np.arange(3),y]).sum();w[k][idx]=o
    self.assertAlmostEqual(float(g[k][idx]),float((plus-minus)/(2*h)),delta=.001)
if __name__=='__main__':unittest.main()
