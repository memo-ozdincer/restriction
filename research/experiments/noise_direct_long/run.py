#!/usr/bin/env python3
"""Exact terminal-only ordinary RL at larger size; explicit node tick budget."""
import argparse,hashlib,json,time
from pathlib import Path
import numpy as np
import base
ROOT=Path(__file__).resolve().parent
MODES=('direct8','direct16','direct32','direct32x10','curriculum','curriculumx10','direct256x10')
WIDTHS=(6,8,12,16,32)
def load():
 info=json.loads((ROOT/'checkpoint.json').read_text())
 cp=ROOT/'checkpoint.npz';assert hashlib.sha256(cp.read_bytes()).hexdigest()==info['checkpoint_sha256']
 with np.load(cp) as z:ds=[{k:z[f'{name}_{k}'].copy() for k in info['keys']} for name in ('w','m','v')]
 assert base.hash_state(*ds)==info['source_fork_hash']
 return (*ds,info)
def streams(info,j):
 if j==0:
  r=[np.random.default_rng() for _ in range(3)]
  for x,s in zip(r,info['rng_states']):x.bit_generator.state=s
  return r
 return [np.random.default_rng(np.random.SeedSequence([43,j,role,20261130])) for role in range(3)]
def tasks(rng,n,width):
 # Same sampling as base.tasks(random), arbitrary precision labels.
 a=rng.integers(2,size=(n,width),dtype=np.int64);b=rng.integers(2,size=(n,width),dtype=np.int64);ci=rng.integers(2,size=n,dtype=np.int64)
 x=np.zeros((n,width+1,4),'f');x[:,1:,0]=a;x[:,1:,1]=b;x[:,0,2]=1;x[:,0,3]=ci
 sums=[sum(int(z)<<i for i,z in enumerate(aa))+sum(int(z)<<i for i,z in enumerate(bb))+int(c) for aa,bb,c in zip(a,b,ci)]
 y=np.array([[(s>>i)&1 for i in range(width+1)] for s in sums],dtype=np.int64)
 assert all(base.scalar_value(z)==s for z,s in zip(x,sums))
 return x,y
def batch(w,x,y,g,t,arng):
 # Complete groups, ordinary objective; microbatch by complete groups to
 # bounding memory, normalized across total B. Same estimator as base.
 B0=len(x);B=B0*g;N=x.shape[1];tot={k:np.zeros_like(z) for k,z in w.items()};wins=mixed=0
 block=min(B0,max(1,8_000_000//(g*N*t*len(w['sum']))))
 for i in range(0,B0,block):
  xx=np.repeat(x[i:i+block],g,axis=0);yy=np.repeat(y[i:i+block],g,axis=0)
  p,_,ca=base.forward(w,xx,t,cache=True)
  acts=(arng.random(p.shape)<p).astype(np.int64)
  hits=np.all(acts==yy,axis=1);assert np.array_equal(hits,[base.verify(a,b) for a,b in zip(xx,acts)])
  scores=hits.reshape(-1,g).astype('f');adv=(scores-scores.mean(1,keepdims=True)).reshape(-1)
  gg=base.backward(w,ca,(p-acts.astype('f'))*adv[:,None]/B)
  for k in tot:tot[k]+=gg[k]
  wins+=int(hits.sum());mixed+=int(np.sum((scores.sum(1)>0)&(scores.sum(1)<g)))
 return tot,dict(attempts=B,wins=wins,mixed=mixed,forward_node_ticks=B*N*t,backward_node_ticks=B*N*t)
def unroll(w,x,ticks):
 h=np.zeros((len(x),x.shape[1],len(w['sum'])),'f');bx=x@w['obs']+w['bias'];near=np.zeros_like(h)
 for t in range(1,max(ticks)+1):
  near[:,1:]=h[:,:-1];h=np.tanh(h@w['self']+near@w['near']+bx)
  if t in ticks:yield t,base.sigmoid(np.concatenate([h[:,1:]@w['sum']+w['sum_b'][0],(h[:,-1]@w['carry']+w['carry_b'][0])[:,None]],1))
def log_exact(p,y):
 q=np.where(y,p,1-p).astype('d')
 with np.errstate(divide='ignore'): return np.log(q).sum(1)
def exact_p(p,y):return np.exp(log_exact(p,y))
def mixed_prob(s,g):return np.clip(-np.expm1(g*np.log1p(-np.minimum(s,1-1e-16)))-s**g,0,1)
def evalit(w,width,ticks,n,seed):
 x,y=tasks(np.random.default_rng(seed),n,width)
 u=np.random.default_rng(seed+45678).random(y.shape);d={}
 for t,p in unroll(w,x,ticks):
  q=np.where(y,p,1-p);a=(u<p);gg=p>.5;s=exact_p(p,y)
  hits=np.all(a==y,axis=1);greedy=np.all(gg==y,axis=1)
  assert np.array_equal(hits,[base.verify(z,b) for z,b in zip(x,a)]) and np.array_equal(greedy,[base.verify(z,b) for z,b in zip(x,gg)])
  lp=log_exact(p,y);mx=float(lp.max());lm=(mx+float(np.log(np.exp(lp-mx).mean()))) if np.isfinite(mx) else None
  d[str(t)]={'n':n,'log10_mean_p':None if lm is None else lm/np.log(10),'log10_max_p':None if not np.isfinite(mx) else mx/np.log(10),'zero_probability_words':int(np.isneginf(lp).sum()),'exact':float(s.mean()),'sampled':int(hits.sum()),'greedy':int(greedy.sum()),'bit':float(q.mean()),'carry':float(q[:,-1].mean()),'expected_mixed':float(mixed_prob(s,16).mean()),'max_p':float(s.max())}
 return d
def eval_all(w,n):
 return {str(width):evalit(w,width,t,n if width<64 else min(n,64),97000+width if width<64 else 98000+width) for width,t in ((5,[6]),(8,[12,16]),(16,[32]),(32,[64]),(64,[128]),(256,[512,1024]))}
def score_screen(a):
 w,m,v,info=load();caps=json.loads((ROOT/'budgets.json').read_text());n=a.eval_n
 init={str(width):evalit(w,width,[2*width] if width<256 else [512,1024],n if width<256 else min(n,128),120000+width) for width in (8,16,32,256)}
 cost=2*24*16*257*512;steps=max(int(v['node_ticks']*10//cost) for v in caps.values())
 # Frozen reference hypothetical moment coast: if all returns constant,
 # exact zero gradient and optimizer can still move (saved Adam momentum).
 coast=[init['256']['512']];zero={k:np.zeros_like(z) for k,z in w.items()}
 for j in range(1,steps):
  base.update(w,m,v,zero,int(info['training_update'])+j,.003)
  coast.append(evalit(w,256,[512],min(n,128),120256)['512'])
 expected=24*sum(z['expected_mixed'] for z in coast)
 out=dict(init=init,direct256_steps_at_10x_max=steps,coast=coast,estimated_mixed_groups=expected,run256=bool(expected>=.01),cost_one_direct256=cost,n=n)
 Path(a.out).write_text(json.dumps(out,indent=2)+'\n');print('SCREEN',json.dumps(out),flush=True)
def schedule(mode,cap):
 if mode.startswith('direct'):
  width=int(mode.removeprefix('direct').split('x')[0]);cost=2*24*16*(width+1)*2*width
  return [width]*(cap//cost)
 used=0;out=[]
 for i,width in enumerate(WIDTHS):
  cost=2*24*16*(width+1)*2*width
  while used+cost<=cap*(i+1)//len(WIDTHS):
   out.append(width);used+=cost
 return out
def train(a):
 start=time.monotonic();w,m,v,info=load();trng,arng,nrng=streams(info,a.stream);BUD=json.loads((ROOT/'budgets.json').read_text())[str(a.stream)]
 budget=BUD['node_ticks']*(10 if a.mode.endswith('x10') else 1);plan=schedule(a.mode,budget)
 if a.smoke:plan=plan[:a.smoke]
 assert plan
 w0=base.hash_state(w,m,v);d={'attempts':0,'wins':0,'mixed':0,'forward_node_ticks':0,'backward_node_ticks':0,'nonzero':0};history=[];prev=None;sha=hashlib.sha256()
 for j,width in enumerate(plan,1):
  x,y=tasks(trng,24,width);sha.update(x.tobytes());sha.update(y.tobytes())
  g,s=batch(w,x,y,16,2*width,arng);gn=base.update(w,m,v,g,info['training_update']+j,.003)
  for k in s:d[k]+=s[k]
  d['nonzero']+=int(gn>0)
  if j in (1,len(plan)) or j%max(1,len(plan)//10)==0 or width!=prev:
   history.append(dict(step=j,width=width,grad_norm=gn,counts=dict(d),native=evalit(w,5,[6],32,97005)['6'],current=evalit(w,width,[2*width],32,120000+width)[str(2*width)]))
  prev=width
 ev=eval_all(w,a.eval_n) if not a.smoke else {'5':evalit(w,5,[6],8,97005)}
 assert d['forward_node_ticks']+d['backward_node_ticks']<=budget
 out=dict(config=vars(a),initial_hash=w0,reference_budget=BUD,budget=budget,plan=plan,counts=d,history=history,eval=ev,task_stream_hash=sha.hexdigest(),weights={k:v.tolist() for k,v in w.items()},seconds=time.monotonic()-start)
 Path(a.out).parent.mkdir(parents=True,exist_ok=True);Path(a.out).write_text(json.dumps(out,indent=2)+'\n');print(a.mode,a.stream,len(plan),d,ev.get('32',{}).get('64'),flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--mode',choices=MODES);p.add_argument('--stream',type=int,choices=(0,1,2),default=0);p.add_argument('--screen',action='store_true');p.add_argument('--smoke',type=int,default=0);p.add_argument('--eval-n',type=int,default=512);p.add_argument('--out',required=True);a=p.parse_args()
 if a.screen:score_screen(a)
 else:assert a.mode;train(a)
