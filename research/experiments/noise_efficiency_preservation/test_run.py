import unittest,tempfile,json,subprocess,sys
from pathlib import Path
import numpy as np
import run,base

class Tests(unittest.TestCase):
    def test_multidepth_matches_independent_backprop(self):
        rng=np.random.default_rng(31);w=base.init(rng,4)
        x,y=base.tasks(rng,4,3,'random');hist=run.forward_all(w,x,32)
        depths=np.array([4,6,32,4]);dl=rng.standard_normal(y.shape,dtype=np.float32)*.02
        g=run.backward_multi(w,x,hist,depths,dl);ref={k:np.zeros_like(z) for k,z in w.items()}
        for t in (4,6,32):
            sel=depths==t
            p,_,cache=base.forward(w,x[sel],t,cache=True)
            self.assertTrue(np.array_equal(p,run.readout(w,hist[t-1][2][sel])))
            gg=base.backward(w,cache,dl[sel])
            for k in ref:ref[k]+=gg[k]
        for k in ref:np.testing.assert_allclose(g[k],ref[k],rtol=1e-5,atol=1e-6)
    def test_budget_and_groups(self):
        w=base.init(np.random.default_rng(31),4);x,y=base.tasks(np.random.default_rng(66),4,3)
        counts=[]
        for mode in ('fixed','mix6','mix32'):
            rng=np.random.default_rng(77);g,c=run.batch(w,x,y,4,mode,rng);counts.append(c)
        self.assertEqual(len({c['attempts'] for c in counts}),1)
        self.assertEqual(len({c['forward_node_ticks'] for c in counts}),1)
        self.assertEqual(len({c['backward_node_ticks'] for c in counts}),1)
        self.assertEqual([c['active_node_ticks'] for c in counts],[16*4*4,16*4*5,16*4*18])
        self.assertEqual([c['attempts4'] for c in counts],[16,8,8])
    def test_optimizer_momentum_and_anchor(self):
        w=base.init(np.random.default_rng(31),4);a=run.copy(w);m={k:np.ones_like(v)*.01 for k,v in w.items()};v={k:np.ones_like(z)*.01 for k,z in w.items()}
        zero={k:np.zeros_like(z) for k,z in w.items()}
        for mode in ('skip','current'):
            q,mm,vv=run.copy(w),run.copy(m),run.copy(v)
            clock,step,nz,e=run.optimizer(q,mm,vv,zero,4000,mode,a,.01)
            self.assertEqual(step,0);self.assertFalse(nz)
            self.assertEqual(clock,4000 if mode=='skip' else 4001)
        q,mm,vv=run.copy(w),run.copy(m),run.copy(v)
        clock,step,nz,e=run.optimizer(q,mm,vv,zero,4000,'fixed',a,.01)
        self.assertGreater(step,0)
        q,mm,vv=run.copy(w),run.copy(m),run.copy(v)
        g={k:np.ones_like(z) for k,z in w.items()}
        for i in range(5):clock,step,nz,e=run.optimizer(q,mm,vv,g,4000+i,'anchor',a,.001)
        self.assertLessEqual(run.norm(run.delta(q,a)),.001001)
        q,mm,vv=run.copy(w),run.copy(m),run.copy(v)
        clock,actual,nz,e=run.optimizer(q,mm,vv,g,4000,'stepmatch',a,.001,.002)
        self.assertAlmostEqual(actual,.002,places=6)
    def test_cli_smoke_all_modes(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'cp.npz';w=base.init(np.random.default_rng(31),4);m={k:np.zeros_like(z) for k,z in w.items()};v=run.copy(m);rng=[np.random.default_rng(i) for i in range(3)]
            np.savez_compressed(p,**{f'{s}_{k}':z for s,d in [('w',w),('m',m),('v',v)] for k,z in d.items()})
            meta={'checkpoint_sha256':run.checksum(p),'state_sha256':base.hash_state(w,m,v),'rng_hash':run.rnghash(rng),'rngs':[r.bit_generator.state for r in rng],
                  'stream':0,'historical_max_diff':0,'config':{'batch':2,'groups':4},'step':4000}
            Path(str(p)+'.json').write_text(json.dumps(meta))
            modes=('anchor','stepmatch','fixed','skip','current','mix6','mix32','frozen')
            for mode in modes:
                out=Path(tmp)/f'{mode}.json'
                cmd=[sys.executable,'run.py','train','--mode',mode,'--checkpoint',str(p),'--out',str(out),'--updates','1','--eval-n','4']
                if mode=='stepmatch':cmd+=['--anchor-record',str(Path(tmp)/'anchor.json')]
                r=subprocess.run(cmd,capture_output=True,text=True)
                self.assertEqual(r.returncode,0,r.stderr)
                rr=json.loads(out.read_text());self.assertIn('256',rr['eval'])
                if mode!='frozen':self.assertEqual(rr['counts']['attempts'],8)

if __name__=='__main__':unittest.main()
