import json,numpy as np,hashlib,sys
from pathlib import Path
P=Path(sys.argv[1]);A=np.asarray([(i,j) for i in range(4) for j in range(4) if i!=j]);I=np.eye(4,dtype=np.uint8);tot=good=0;sha={}
for f in sorted(P.glob('raw_*.npz'),key=lambda p:int(p.stem[4:])):
 z=np.load(f,allow_pickle=False);s=z['states'];a=z['actions'];valid=z['valid'];r=z['reward'];roots=z['roots'];B=s.shape[-1];assert np.array_equal(s[:,0],np.repeat(roots,8,axis=-1));assert (a<12).all()
 # independent batched binary row matrix transitions, not same integer bit operations
 x=((s[:,0,:,None]>>np.arange(16))&1).astype(np.uint8).reshape(-1,B,4,4);u,b=np.indices(x.shape[:2]);finished=np.zeros(x.shape[:2],bool);ln=np.zeros(x.shape[:2],int)
 for t in range(s.shape[1]):
  expected=((s[:,t,:,None]>>np.arange(16))&1).astype(np.uint8).reshape(x.shape);assert np.array_equal(x,expected);assert np.array_equal(valid[:,t],~finished)
  co,ta=A[a[:,t]].transpose(2,0,1);x[u,b,ta]^=x[u,b,co]*(~finished)[...,None];ln+=~finished;finished|=np.all(x==I,axis=(2,3))
 assert np.allclose(r,np.where(finished,(13-ln)/12,0));tot+=len(r)*B;good+=finished.sum();sha[f.name]=hashlib.sha256(f.read_bytes()).hexdigest()
out=dict(proposals=int(tot),successes=int(good),raw_sha256=sha)
(P/'verified_training.json').write_text(json.dumps(out,indent=2));print(out,flush=True)
