import os
os.environ['VECLIB_MAXIMUM_THREADS']='1';os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np,json,hashlib,time,sys
from pathlib import Path
from run import dp,prob
P=Path(__file__).resolve().parent;TMP=Path('/tmp/deep-alpha-transfer');w=np.load(TMP/'cnotrl-weights.npz',allow_pickle=False)
# notebook source uses default PPO MlpPolicy, no action masks, upper then lower target/source
ACT=[(int(s),int(t)) for t,s in zip(*np.triu_indices(8,k=1))]+[(int(s),int(t)) for t,s in zip(*np.tril_indices(8,k=-1))];assert len(ACT)==56
I=sum(1<<(9*i) for i in range(8))

def moves(x,act=ACT):
 x=np.asarray(x,np.uint64);return np.stack([x^(((x>>(8*i))&255)<<(8*j)) for i,j in act],axis=-1)
def embed(x):return sum(((int(x)>>(5*i))&31)<<(8*i) for i in range(5))+sum(1<<(9*i) for i in range(5,8))
def forward(s):
 x=((np.array(s,np.uint64)[:,None]>>np.arange(64,dtype=np.uint64))&1).astype('f')
 for k in ('mlp_extractor.policy_net.0','mlp_extractor.policy_net.2'):
  x=np.tanh(x@w[k+'.weight'].T+w[k+'.bias'])
 return x@w['action_net.weight'].T+w['action_net.bias']
def verify(s,seq):
 truth=[sum((((s>>(8*i))&255)&x).bit_count()%2<<i for i in range(8)) for x in range(256)]
 for i,j in seq:truth=[v^(((v>>i)&1)<<j) for v in truth]
 assert truth==list(range(256))
def audit(mode,states,d,roots,act):
 order=np.argsort(d,kind='stable');st=states[order];d=d[order];look={int(s):i for i,s in enumerate(st)};gid=np.asarray([look[int(s)] for s in roots]);nei=moves(st,act);T=np.array([[look.get(int(x),i) for x in row] for i,row in enumerate(nei)],np.int32);g=d[T]==d[:,None]-1;indices=[ACT.index(x) for x in act];z=forward(st);p=prob(z,1)[:,indices];v,pre,fr,aa,good,gc=dp(p,T,d);temp4=dp(prob(z,4)[:,indices],T,d)[0];uniform=dp(np.full(p.shape,1/(56 if mode=='full8-exact-GL3' else len(act))),T,d)[0];conditioned=dp(p/p.sum(1,keepdims=True),T,d)[0];rows=[]
 for n,s0 in enumerate(gid):
  r=dict(state=int(st[s0]),distance=int(d[s0]),native=v[s0].tolist(),prefix=pre[s0].tolist(),temp4=temp4[s0].tolist(),uniform=uniform[s0].tolist(),conditioned=conditioned[s0].tolist())
  s=s0;k=2;seq=[];trace=[]
  while d[s]>0:
   if k and fr[s,k]:a=aa[s,k];k-=1;force=True
   else:a=int(np.argmax(np.where(good[s],p[s]*v[T[s],k],-1)));force=False
   seq.append(act[a]);trace.append(dict(action=list(act[a]),p=float(p[s,a]),forced=force,state=int(st[s])));s=T[s,a]
  verify(r['state'],seq);assert len(seq)==r['distance'];r['witness']=trace;rows.append(r)
 native=np.array([r['native'] for r in rows]);rare=(native[:,0]<.001)&(native[:,2]>.9);s=dict(n=len(rows),distance_range=[min(d),max(d)],q=native.mean(0).tolist(),rare2=int(rare.sum()),rare2_one_low=int((rare&(native[:,1]<.9)).sum()),prefix2_low=int((rare&(np.array([r['prefix'][2] for r in rows])<.9)).sum()),conditioned_q=np.array([r['conditioned'] for r in rows]).mean(0).tolist(),temp4=np.array([r['temp4'] for r in rows]).mean(0).tolist(),uniform=np.array([r['uniform'] for r in rows]).mean(0).tolist());print(mode,s,flush=True);return dict(summary=s,rows=rows)
if __name__=='__main__':
 # n=3 exact all 8-wire action routes; GL3 all states including identity
 states,d=zip(*[(int(a),int(b)) for a,b in map(str.split,(TMP/'cnotrl-union.txt').read_text().splitlines())]);roots=list(map(int,(TMP/'cnotrl-roots.txt').read_text().splitlines()));out={'full8-exact-GL3':audit('full8-exact-GL3',np.array(states,np.uint64),np.array(d),roots,ACT)}
 # n=5 restricted GL5-subspace routes, exact only for this restricted path event, no claim about full 8-wire optimum
 u=np.fromfile(TMP/'ALL-id-union.bin',np.uint32);d5=np.memmap(TMP/'ALL-id-dist.bin',mode='r',dtype='u1');out['GL5-subspace']=audit('GL5-subspace',np.array([embed(x) for x in u],np.uint64),d5[u].astype(int),[embed(x) for x in u[:228]],[a for a in ACT if max(a)<5]);out['model_sha256']=hashlib.sha256(Path('/tmp/cnotrl-research/model/best_model_8.zip').read_bytes()).hexdigest();out['model_revision']='ca917d0681e4ab8e9c6aece9e1f55a4cd4b2d619';(P/'cnotrl.json').write_text(json.dumps(out,indent=2,default=lambda x:x.item()))
