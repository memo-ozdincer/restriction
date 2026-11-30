import unittest, subprocess, tempfile, sys, json
from pathlib import Path
import numpy as np
import run
class Tests(unittest.TestCase):
    def test_generator(self):
        for n in (1,2):
            for lo,hi in [(1,3),(4,6)]:
                for f,g,b,p,k in run.bank(83,8,n,lo,hi):
                    self.assertEqual(run.dist(f,b,p,g,hi),k)
                    self.assertTrue(lo<=k<=hi)
                    for a in run.actions(f,b,p):
                        self.assertEqual(run.push(b,a),run.primitive_replay(f,b,p,a[3]))
    def test_disjoint(self):
        t,e=run.banks(16)
        sets=[set(map(run.key,t))]+[set(map(run.key,b)) for b in e.values()]
        for i,a in enumerate(sets):
            for b in sets[i+1:]:self.assertFalse(a&b)
    def test_backward(self):
        rng=np.random.default_rng(41)
        b=run.bank(3,3,2,1,3)
        x,m,c,v,aa=run.setup(b,[(z[2],z[3]) for z in b]);P=run.init(42)
        p,cache=run.forward(P,x,m,c,v,6,'fixed',rng)
        # Legal logit gradient of negative log probability first legal action
        dl=p.copy();dl[:,0]-=1
        g=run.backward(P,cache,dl)
        def loss():
            p,_=run.forward(P,x,m,c,v,6,'fixed',rng)
            return -np.log(p[:,0]).sum()
        for k in P:
            idx=np.unravel_index(np.argmax(np.abs(g[k])),g[k].shape);o=P[k][idx]
            eps=.001
            P[k][idx]=o+eps;a=loss();P[k][idx]=o-eps;b=loss();P[k][idx]=o
            self.assertAlmostEqual(float(g[k][idx]),float((a-b)/(2*eps)),delta=.002)
    def test_rollout(self):
        for k in ('fixed','noise','logit'):
            g,w=run.rollout(run.init(42),run.bank(1,4,2,1,3),4,6,k,np.random.default_rng(2),np.random.default_rng(3))
            self.assertTrue(0<=w<=16)
            self.assertTrue(all(np.all(np.isfinite(v)) for v in g.values()))
    def test_cli_all_modes(self):
        with tempfile.TemporaryDirectory() as d:
            for mode in ('fixed','noise','logit'):
                path=Path(d)/f'{mode}.json'
                subprocess.run([sys.executable,str(Path(run.__file__)), '--mode',mode,'--seed','42','--updates','2','--batch','2','--groups','4','--eval','4','--out',str(path)],check=True,capture_output=True,text=True)
                result=json.loads(path.read_text())
                self.assertEqual(result['config']['mode'],mode)
                self.assertEqual(result['attempts'],16)
                self.assertEqual(set(result['results']),{'same1','same2','long1','long2'})
                for e in result['results'].values():
                    self.assertEqual(set(e),{'6','12','18','32'})
                    self.assertTrue(all(0<=w<=n==16 for w,n in e.values()))
if __name__=='__main__':unittest.main()
