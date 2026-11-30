import itertools,unittest
import numpy as np
import run

class Tests(unittest.TestCase):
    def test_geometry_and_exact_mass(self):
        for r,c in [(2,2),(2,3),(3,3)]:
            g=run.geometry(r,c);n=r*c;all_masks=np.asarray(list(itertools.product(range(2),repeat=n)),np.uint8)
            x=(np.arange(n,dtype=np.uint8)%2@g.A)%2 # arbitrary solvable
            vec=~np.any((x+all_masks@g.A)%2,axis=1)
            self.assertTrue(np.array_equal(vec,[run.scalar_verify(g,x,a) for a in all_masks]))
            self.assertEqual(int(vec.sum()),len(g.null))
            self.assertEqual(len(np.unique(g.null,axis=0)),len(g.null))
            P=run.init(np.random.default_rng(4),5)
            rng=np.random.default_rng(33);w=rng.integers(0,2,(8,n),dtype=np.uint8);lights=(w@g.A)%2
            p,_=run.forward(P,g,lights,6,rng)
            brute=np.where(all_masks[None,:,:],p[:,None,:],1-p[:,None,:]).prod(-1,dtype=np.float64)
            good=~np.any((lights[:,None,:]+(all_masks@g.A)[None,:,:])%2,axis=-1)
            exact=float((good*brute).sum(1).mean())
            self.assertAlmostEqual(exact,run.evaluate(P,g,8,6,33)['exact'],places=7)
    def test_gradient_noise(self):
        g=run.geometry(2,3);P=run.init(np.random.default_rng(4),5);lights=np.random.default_rng(3).integers(0,2,(4,6),dtype=np.uint8)
        dl=np.random.default_rng(11).normal(size=lights.shape).astype('f')
        for noise in (False,True):
            _,cache=run.forward(P,g,lights,6,np.random.default_rng(2),noise);G=run.backward(P,cache,dl)
            def loss():
                _,ca=run.forward(P,g,lights,6,np.random.default_rng(2),noise)
                return float(np.sum((ca[2]@P['out']+P['out_bias'])*dl))
            for k,i in [('near',(2,3)),('self',(1,2)),('obs',(0,2)),('out',(3,)),('out_bias',(0,)),('bias',(2,))]:
                v=P[k][i];eps=.001;P[k][i]=v+eps;hi=loss();P[k][i]=v-eps;lo=loss();P[k][i]=v
                self.assertAlmostEqual((hi-lo)/(2*eps),float(G[k][i]),delta=.001)
    def test_matched_control(self):
        g=run.geometry(2,3);P=run.init(np.random.default_rng(4),5);grads=[];counts=[]
        for mode in run.MODES:
            q,r=run.batch(P,g,4,8,np.random.default_rng(1),np.random.default_rng(2),np.random.default_rng(3),mode)
            grads.append(q);counts.append(r)
        self.assertEqual(counts[1],counts[2])
        self.assertTrue(any(not np.array_equal(grads[1][k],grads[2][k]) for k in P))
        for k in ['attempts','ticks_forward','ticks_backward']:self.assertEqual(len({q[k] for q in counts}),1)
if __name__=='__main__':unittest.main()
