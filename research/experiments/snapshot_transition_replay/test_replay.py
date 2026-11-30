import unittest,json
from pathlib import Path
import numpy as np
import replay
import run
import corridor
class Tests(unittest.TestCase):
 def test_capture_restoration(self):
  for mode in ('same','independent'):
   for cap in json.loads((Path('reference')/f'{mode}-42.json').read_text())['captures']:
    P,m,v,rngs=replay.restore(cap)
    self.assertEqual(run.hash_state(P,m,v,rngs),cap['state_hash'])
 def test_zero_step(self):
  cap=json.loads(Path('reference/same-42.json').read_text())['captures'][0]
  P,m,v,rngs=replay.restore(cap);Q,M,V,R=replay.restore(cap)
  g={k:np.zeros_like(x) for k,x in P.items()}
  corridor.update(P,m,v,g,576,.003);corridor.update(Q,M,V,g,576,.003)
  self.assertEqual(run.hash_state(P,m,v,rngs),run.hash_state(Q,M,V,R))
  self.assertEqual(replay.norm(replay.diff(P,Q)),0)
if __name__=='__main__':unittest.main()
