from pathlib import Path
import sys,json,time, numpy as np
P=Path(__file__).resolve().parent;A=P.parent/'paper2_automated_certification_20261203';sys.path.insert(0,str(A))
import synthesize as b, adder_context as ctx

def panel(s,K,restrict=False):
 ctx.K=K
 r=json.load(open(A/'adder_context'/f'K3-noise30-{s}.json'));p=P.parent/r['source'];assert b.hashfile(p)==r['source_sha'];w={k:np.asarray(v,dtype='d') for k,v in json.load(open(p))['weights'].items()}
 vals,obs,opts,out,N=ctx.grammar_ctx('addition',w);keys=list(vals);
 if restrict:
  keys=[k for k in keys if k=='L0' or (k[0]=='B' and all(x in ('010','100') for x in k[1:].split('_')))];opts={k:[p for p in opts[k] if not p or p[0] in keys] for k in keys}
 idx={k:i for i,k in enumerate(keys)}; S=w['self'];off=np.array([obs[k]@w['obs']+w['bias'] for k in keys]);target=np.array([r['proposal'].get(k,np.array([[-b.R]*16,[b.R]*16])) for k in keys]);pre=np.array([idx[p[0]] if p else -1 for k in keys for p in opts[k]]);own=np.array([idx[k] for k in keys for p in opts[k]]);M=len(keys);H=16
 def update(h):
  z=b.lin(h.transpose(1,0,2),S) if False else np.stack([h[:,0]@np.maximum(S,0)+h[:,1]@np.minimum(S,0),h[:,1]@np.maximum(S,0)+h[:,0]@np.minimum(S,0)],1)
  v=np.stack([h[:,0]@np.maximum(N,0)+h[:,1]@np.minimum(N,0),h[:,1]@np.maximum(N,0)+h[:,0]@np.minimum(N,0)],1)
  v=v[pre];v[pre<0]=0
  im=np.tanh(z[own]+v+off[own,None,:])+np.array([[[-b.EPS],[b.EPS]]]);lo=np.full((M,H),np.inf);hi=np.full((M,H),-np.inf);np.minimum.at(lo,own,im[:,0]);np.maximum.at(hi,own,im[:,1]);return np.stack([lo,hi],1)
 h=np.zeros((M,2,H));traj=[h.copy()]
 for t in range(1,65):
  h=update(h);traj.append(h.copy());width=np.max(h[:,1]-h[:,0],1);inside=np.all((h[:,0]>=target[:,0])&(h[:,1]<=target[:,1]),axis=1);print(s,K,t,round(width.max(),4),int((width>0.3).sum()),int(inside.sum()),M,flush=True)
 np.savez_compressed(P/f'warmup-{s}-k{K}-r{int(restrict)}.npz',trajectory=np.array(traj),keys=keys)
if __name__=='__main__':
 panel(2,3,True)
