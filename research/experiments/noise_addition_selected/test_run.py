import unittest
from pathlib import Path
import numpy as np
import run,base

class Tests(unittest.TestCase):
    def test_checkpoint_exact(self):
        w,m,v,info=run.load(run.ROOT/'checkpoint.npz',run.ROOT/'checkpoint.json')
        self.assertEqual(base.hash_state(w,m,v),info['source_fork_hash'])
        self.assertGreater(info['qualification_native']['exact'],.9)
        self.assertTrue(any(np.any(z) for z in m.values()))
        self.assertTrue(any(np.any(z) for z in v.values()))
    def test_streams(self):
        *_,info=run.load(run.ROOT/'checkpoint.npz',run.ROOT/'checkpoint.json')
        hashes=[]
        for j in run.STREAMS:
            a=run.streams(info,j);b=run.streams(info,j);self.assertEqual(run.rng_hash(a),run.rng_hash(b))
            hashes.append(run.rng_hash(a))
        self.assertEqual(len(set(hashes)),3)
        restored=run.streams(info,0)
        self.assertEqual([r.bit_generator.state for r in restored],info['rng_states'])
    def test_matched_update_stream(self):
        w,m,v,info=run.load(run.ROOT/'checkpoint.npz',run.ROOT/'checkpoint.json')
        h=[]
        for mode in run.MODES:
            a,b,c=run.streams(info,0);width=int(a.integers(1,6));x,y=base.tasks(a,24,width,'random')
            _,s=base.batch(w,x,y,16,mode,b,c)
            self.assertEqual(s['forward_ticks'],18*24*16)
            self.assertEqual(s['backward_ticks'],6*24*16)
            h.append(run.rng_hash((a,b,c)))
        self.assertEqual(len(set(h)),1)
if __name__=='__main__':unittest.main()
