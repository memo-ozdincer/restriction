import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['VECLIB_MAXIMUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
from pathlib import Path
import numpy as np,json,hashlib,sys
P=Path(__file__).resolve().parent;SRC=P.parents[1]/'consequence_council_20261203/benchmark/reset'
sys.path.insert(0,str(SRC));from train import logits
D=np.load(SRC/'train.npz');E=np.load(SRC/'eval.npz');w=dict(np.load(SRC/'ordinary/final.npz'));X=D['states'];z=logits(w,X)
C=json.load(open(SRC/'coverage.json'));assert C['test_ids']==E['test'].tolist()
np.savez_compressed(P/'inputs.npz',matrices=X.reshape(-1,4,4).astype(np.uint8),T=D['T'],goal=D['goal'],roots=E['test'],budgets=E['testbudget'],old_q=E['base_q'][E['test']],logits=z,orbit_ids=np.asarray(C['orbit_ids'],np.int32))
files=[SRC/'train.npz',SRC/'eval.npz',SRC/'ordinary/final.npz',SRC/'coverage.json']
(P/'provenance.json').write_text(json.dumps(dict(source_hashes={str(f.relative_to(P.parents[2])):hashlib.sha256(f.read_bytes()).hexdigest() for f in files},roots=len(E['test']),native_initial_model='actual AlphaCNOT released mixed identity checkpoint; prior ordinary terminal RL zero valid rewards, zero updates',logit_shape=list(z.shape)),indent=2))
