import unittest,copy
import numpy as np
import base,run
class Tests(unittest.TestCase):
 def setUp(self):
  self.w,_,_,_=run.load(run.ROOT/'checkpoint.npz',run.ROOT/'checkpoint.json')
  self.x,self.y=base.tasks(np.random.default_rng(3),24,5,'random')
 def test_fixed_exact(self):
  a,b=np.random.default_rng(4),np.random.default_rng(5)
  c,d=copy.deepcopy(a),copy.deepcopy(b)
  g,s=base.batch(self.w,self.x,self.y,16,'fixed',a,b)
  gg,ss=run.exploration_batch(self.w,self.x,self.y,16,'fixed',c,d,0,2401)
  for k in g:np.testing.assert_array_equal(g[k],gg[k])
  for k in s:self.assertEqual(s[k],ss[k])
  self.assertEqual(run.rng_hash([a,b]),run.rng_hash([c,d]))
 def test_control_weight_and_rng(self):
  # deliberately moderate random policy so enough mixed groups appear.
  w=base.init(np.random.default_rng(42),16)
  rows=[]
  for mode in ('rare','rare-shuffle','temp','entropy'):
   a,b=np.random.default_rng(4),np.random.default_rng(5)
   g,s=run.exploration_batch(w,self.x,self.y,64,mode,a,b,0,2401)
   self.assertAlmostEqual(s['weight_mean'],1.,places=6)
   self.assertTrue(all(np.isfinite(z).all() for z in g.values()))
   rows.append((s,run.rng_hash([a,b])))
  self.assertEqual(len({r[1] for r in rows}),1)
  for k in ('attempts','forward_ticks','backward_ticks','weight_min','weight_max','wins','mixed'):
   self.assertEqual(rows[0][0][k],rows[1][0][k])
 def test_entropy_derivative(self):
  z=np.linspace(-3,3,19);p=base.sigmoid(z)
  def neg_ent(z):
   p=base.sigmoid(z);return (p*np.log(p)+(1-p)*np.log(1-p)).sum()
  eps=1e-5;v=np.cos(z);g=(neg_ent(z+eps*v)-neg_ent(z-eps*v))/(2*eps)
  self.assertAlmostEqual(g,float((p*(1-p)*z*v).sum()),places=7)
 def test_temperature_derivative(self):
  z=np.linspace(-3,3,19);p=base.sigmoid(z/2);a=np.arange(len(z))%2
  def nll(z):
   p=base.sigmoid(z/2);return -np.log(np.where(a,p,1-p)).sum()
  eps=1e-5;v=np.cos(z);g=(nll(z+eps*v)-nll(z-eps*v))/(2*eps)
  self.assertAlmostEqual(g,float(((p-a)*.5*v).sum()),places=7)
if __name__=='__main__':unittest.main()
