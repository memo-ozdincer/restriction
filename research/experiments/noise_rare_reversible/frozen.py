import argparse,json,time,hashlib
from pathlib import Path
import numpy as np
import run
def policy(w,s,ticks,h=None):
 x=run.HOT[s].reshape(len(s),-1);bx=x@w['obs']+w['bias']
 if h is None:h=np.zeros((len(s),run.H),'f')
 for _ in range(ticks):h=np.tanh(h@w['self']+bx)
 z=h@w['out']+w['ob'];p=np.exp(z-z.max(1,keepdims=True));return p/p.sum(1,keepdims=True)
def sample(w,start,ticks,horizon,perturb=False):
 # Each setting uses identical action uniforms and hidden initial draws;
 # draw even for unperturbed runs to maintain stream pairing.
 ar=np.random.default_rng(81111);pr=np.random.default_rng(81112);s=start.copy();B=len(s);alive=(s!=run.GOAL).any(1);acts=np.zeros((B,horizon),int);length=np.full(B,horizon,int)
 for i in range(horizon):
  h=pr.uniform(-1,1,(B,run.H)).astype('f');p=policy(w,s,ticks,h if perturb else None);a=(ar.random(B)[:,None]>np.cumsum(p,1)).sum(1).clip(0,run.A-1);acts[:,i]=a;s=np.where(alive[:,None],run.TABLE[a[:,None],s],s);hit=alive&(s==run.GOAL).all(1);length[hit]=i+1;alive&=~hit
 wins=np.flatnonzero(~alive)
 for j in wins:assert run.verify(4,run.GOAL,[run.GATES[a] for a in acts[j,:length[j]]],horizon,start[j])['reward']
 return dict(n=B,hits=len(wins),lengths=length[wins].tolist(),shortest_hits=int((length[wins]<=10).sum()))
def exact(w,ticks):
 old=run.TICKS;run.TICKS=ticks;p=run.exact_root(w);run.TICKS=old;return p
def main(a):
 r=json.loads(Path(a.policy).read_text());w={k:np.array(v,'f') for k,v in r['weights'].items()};banks={m:run.starts(m,1024 if m=='root' else 256,np.random.default_rng(92100+int(m[4:] or '0') if m!='root' else 92100))[0] for m in ('root','goal4','goal5','goal8','goal10')}
 E={}
 for ticks in (1,3,6,12,24):
  E[f'ticks{ticks}']=dict(exact_root=exact(w,ticks),samples={m:sample(w,s,ticks,10) for m,s in banks.items()})
 for ticks in (3,12):
  for horizon in (16,24,32,64):E[f'ticks{ticks}-h{horizon}']={m:sample(w,s,ticks,horizon) for m,s in banks.items()}
 for ticks in (3,12):E[f'perturb{ticks}']={m:sample(w,s,ticks,10,True) for m,s in banks.items()}
 out=dict(mode=r['mode'],seed=r['seed'],policy_sha256=hashlib.sha256(Path(a.policy).read_bytes()).hexdigest(),bank_hashes={m:hashlib.sha256(v.tobytes()).hexdigest() for m,v in banks.items()},eval=E);Path(a.out).write_text(json.dumps(out,separators=(',',':'))+'\n');print(r['mode'],r['seed'],{k:v['exact_root'] for k,v in E.items() if 'exact_root'in v},flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--policy',required=True);p.add_argument('--out',required=True);main(p.parse_args())
