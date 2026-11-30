import unittest
import numpy as np
import run

class Tests(unittest.TestCase):
    def test_truth_compiler_balance(self):
        for shape in ('full','skew'):
            bs=run.make_batch(np.random.default_rng(1),20,1,5,shape)
            self.assertEqual(sum(b[-1] for b in bs),10)
            for x,ch,pa,r,y in bs:
                self.assertTrue(np.all(x.sum(1)==1))
                self.assertEqual(pa[r],-1)
                for j,k in enumerate(pa):
                    if k>=0:self.assertIn(j,ch[k])
    def test_permutation_invariance(self):
        e=('xor',('or',1,0),('and',1,1))
        a=run.compile_expr(e,np.random.default_rng(1));b=run.compile_expr(e,np.random.default_rng(2))
        P=run.init(np.random.default_rng(5),4)
        x,ch,pa,r,y=run.pack([a,b]);p,_,_=run.forward(P,x,ch,r,None,6,np.random.default_rng(1),0)
        np.testing.assert_allclose(p[0],p[1],atol=1e-7)
    def test_receptive_field(self):
        def chain(k,v):
            return v if k==0 else ('xor',0,chain(k-1,v))
        # identical serialization (only leaf value changes) and topology.
        a=run.compile_expr(chain(8,0),np.random.default_rng(5))
        b=run.compile_expr(chain(8,1),np.random.default_rng(5))
        P=run.init(np.random.default_rng(5),4)
        x,ch,pa,r,y=run.pack([a,b]);p,_,_=run.forward(P,x,ch,r,None,6,np.random.default_rng(1),0)
        self.assertEqual(p[0],p[1]);self.assertNotEqual(y[0],y[1])
    def test_gradient_shared_donor(self):
        boards=run.make_batch(np.random.default_rng(4),2,2,2)
        x,ch,pa,r,y=run.pack([boards[0]]*2+[boards[1]]*2)
        P=run.init(np.random.default_rng(4),3)
        idx=np.array([0,0,3,3]);dl=np.array([.1,.4,-.2,.3],'f')
        def objective_and_grad():
            rng=np.random.default_rng(31)
            _,h,pc=run.forward(P,x,ch,r,None,3,rng,.1)
            p,h2,ca=run.forward(P,x,ch,r,h[idx],3,rng,.1)
            g,dh=run.backward(P,ca,ch,pa,dl)
            donor=np.zeros_like(h);np.add.at(donor,idx,dh)
            g0,_=run.backward(P,pc,ch,pa,np.zeros(len(r),'f'),donor)
            g={k:g[k]+g0[k] for k in g}
            return float(np.sum((h2[np.arange(len(r)),r]@P['out']+P['ob'][0])*dl)),g
        _,g=objective_and_grad()
        for k,coord in [('self',(0,1)),('child',(1,2)),('obs',(1,2)),('bias',(1,)),('out',(1,)),('ob',(0,))]:
            old=P[k][coord];P[k][coord]=old+.001
            plus,_=objective_and_grad();P[k][coord]=old-.001
            minus,_=objective_and_grad();P[k][coord]=old
            self.assertAlmostEqual((plus-minus)/.002,float(g[k][coord]),delta=2e-4)
    def test_matched_compute(self):
        boards=run.make_batch(np.random.default_rng(4),6,2,2)
        P=run.init(np.random.default_rng(4),3)
        res=[run.train_batch(P,boards,4,mode,*[np.random.default_rng(i) for i in (1,2,3)],0) for mode in ('fixed','independent','same')]
        for g,c in res:
            for k in ('ticks','node_ticks','wins','attempts','mixed'):
                self.assertEqual(c[k],res[0][1][k])
            for k in g:np.testing.assert_allclose(g[k],res[0][0][k],atol=1e-7)
        self.assertEqual(res[0][1]['reused_uses'],0)
        self.assertGreater(res[2][1]['reused_uses'],0)
    def test_schedule(self):
        self.assertEqual(run.mode_at('same-switch',100,100,400),'fixed')
        self.assertEqual(run.mode_at('same-switch',400,100,400),'same')
        self.assertEqual(run.mode_at('same-switch',401,100,400),'fixed')

if __name__=='__main__':unittest.main()
