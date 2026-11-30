import argparse,hashlib,json,math,time
from pathlib import Path
import numpy as np
from environment import gate_library,gate_permutation,execute,verify
ROOT=Path(__file__).resolve().parent
TASK=json.loads((ROOT/'task.json').read_text());GOAL=np.array(TASK['target'],np.uint8);START=np.arange(16,dtype=np.uint8);GATES=gate_library(4);TABLE=np.array([gate_permutation(4,g) for g in GATES],np.uint8);A=len(GATES);HOT=np.eye(16,dtype='f');H=32;TICKS=3;BATCH=64;HORIZON=10
def init(seed):
 r=np.random.default_rng(seed);return {'obs':r.normal(0,.08,(256,H)).astype('f'),'self':r.normal(0,.3/math.sqrt(H),(H,H)).astype('f'),'bias':np.zeros(H,'f'),'out':r.normal(0,.05,(H,A)).astype('f'),'ob':np.zeros(A,'f')}
def starts(mode,B,rng):
 if mode=='root':return np.tile(START,(B,1)),0
 depth=int(mode[4:]);s=np.tile(GOAL,(B,1));lens=rng.integers(1,depth+1,size=B);cost=int(lens.sum())
 for i in range(depth):
  a=rng.integers(A,size=B);s=np.where((i<lens)[:,None],TABLE[a[:,None],s],s)
 done=(s==GOAL).all(1)
 if done.any():s[done],extra=starts(mode,int(done.sum()),rng);cost+=extra
 return s,cost
def forward(w,state,noise=None,cache=False):
 x=HOT[state].reshape(len(state),-1);bx=x@w['obs']+w['bias'];h=np.zeros((len(x),H),'f');hist=[]
 for t in range(TICKS):
  prev=h;z=np.tanh(h@w['self']+bx);h=z if noise is None else z+noise[t]
  if cache:hist.append((prev,z))
 z=h@w['out']+w['ob'];p=np.exp(z-z.max(1,keepdims=True));p/=p.sum(1,keepdims=True)
 return p,(x,h,hist)
def backward(w,ca,dl):
 x,h,hist=ca;g={k:np.zeros_like(v) for k,v in w.items()};g['out']=h.T@dl;g['ob']=dl.sum(0);dh=dl@w['out'].T
 for prev,z in reversed(hist):
  q=dh*(1-z*z);g['self']+=prev.T@q;g['obs']+=x.T@q;g['bias']+=q.sum(0);dh=q@w['self'].T
 return g
def rollout(w,state,ar,pr=None,noisy=False,train=False):
 s=state.copy();B=len(s);alive=(s!=GOAL).any(1);hist=[];acts=np.zeros((B,HORIZON),np.int16);nactive=0;end=np.full(B,HORIZON,int)
 for i in range(HORIZON):
  eps=pr.standard_normal((TICKS,B,H),dtype='f') if pr is not None else None
  p,ca=forward(w,s,.3*eps if noisy else None,train);a=(ar.random(B)[:,None]>np.cumsum(p,1)).sum(1).clip(0,A-1);acts[:,i]=a
  if train:hist.append((p,ca,a,alive.copy()))
  nactive+=int(alive.sum());s=np.where(alive[:,None],TABLE[a[:,None],s],s);hit=alive&(s==GOAL).all(1);end[hit]=i+1;alive&=~hit
 reward=(~alive).astype('f');wins=np.flatnonzero(reward)
 # Independent scalar replay of every terminal success.
 for j in wins:
  assert verify(4,GOAL,[GATES[a] for a in acts[j,:end[j]]],HORIZON,state[j])['reward']
 g={k:np.zeros_like(v) for k,v in w.items()}
 if train:
  adv=reward-reward.mean()
  if np.any(adv):
   for p,ca,a,mask in hist:
    dl=-p.copy();dl[np.arange(B),a]+=1;dl*=((adv*mask)/B)[:,None]
    for k,v in backward(w,ca,dl).items():g[k]+=v
 return int(len(wins)),nactive,g,acts[wins[0],:end[wins[0]]].tolist() if len(wins) else None
def step(w,m,v,g,t):
 norm=math.sqrt(sum(float((a*a).sum()) for a in g.values()));q=min(1,1/max(norm,1e-12))
 for k in w:
  a=q*g[k];m[k]=.9*m[k]+.1*a;v[k]=.999*v[k]+.001*a*a;w[k]+=.003*(m[k]/(1-.9**t))/(np.sqrt(v[k]/(1-.999**t))+1e-8)
def exact_root(w):
 # Audit only; values never return to optimization. Existing certified shortest DAG.
 dag=json.loads((ROOT/'dag.json').read_text());values={tuple(START):1.};counts={tuple(START):1}
 for layer in dag:
  s=np.array([r['state'] for r in layer],np.uint8);p=forward(w,s)[0].astype('d');new={};cnew={}
  for j,r in enumerate(layer):
   key=tuple(r['state'])
   for a,dst in r['links']:
    dst=tuple(dst);assert execute(4,[GATES[a]],key)==dst
    new[dst]=new.get(dst,0)+values[key]*p[j,a];cnew[dst]=cnew.get(dst,0)+counts[key]
  values,counts=new,cnew
 assert counts=={tuple(GOAL):39};return values[tuple(GOAL)]
def eval_(w):
 out={'exact_root':exact_root(w)}
 for mode in ('root','goal4','goal5','goal8'):
  st,_=starts(mode,256,np.random.default_rng(77001+len(mode)));hits,_,_,example=rollout(w,st,np.random.default_rng(77011+len(mode)));out[mode]=dict(hits=hits,n=256,example=example)
 return out
def digest(w,m,v):return hashlib.sha256(b''.join(a.tobytes() for z in (w,m,v) for a in z.values())).hexdigest()
def main(a):
 w=init(a.seed);m={k:np.zeros_like(z) for k,z in w.items()};v={k:np.zeros_like(z) for k,z in w.items()};tr,ar,pr=[np.random.default_rng(a.seed+j) for j in (20000,30000,40000)];counts=dict(wins=0,root_wins=0,active_actions=0,reset_actions=0,mixed=0,proposals=0,forward_ticks=0,backward_padded_ticks=0);hist=[];fork=None;first_root=None;start=time.time()
 for t in range(1,10001):
  domain='root' if a.mode=='root' or t>6000 else 'goal4';noise=(a.mode in ('exposure','both') and 3000<t<=6000) or (a.mode in ('rootnoise','both') and t>6000)
  st,cost=starts(domain,BATCH,tr);wins,active,g,example=rollout(w,st,ar,pr,noise,True);step(w,m,v,g,t)
  counts['wins']+=wins;counts['root_wins']+=wins if domain=='root' else 0;counts['mixed']+=int(0<wins<BATCH);counts['active_actions']+=active;counts['reset_actions']+=cost;counts['proposals']+=BATCH;counts['forward_ticks']+=BATCH*HORIZON*TICKS;counts['backward_padded_ticks']+=BATCH*HORIZON*TICKS
  if domain=='root' and wins and first_root is None:first_root=dict(update=t,actions=example)
  if t==3000:fork=digest(w,m,v)
  if t in (3000,6000,10000) or t%1000==0:
   e=eval_(w);hist.append(dict(update=t,eval=e,counts=dict(counts)));print(a.seed,a.mode,t,wins,e['exact_root'],e['goal4']['hits'],flush=True)
 r=dict(seed=a.seed,mode=a.mode,config=vars(a),fork=fork,first_root=first_root,counts=counts,history=hist,weights={k:z.tolist() for k,z in w.items()},seconds=time.time()-start);Path(a.out).write_text(json.dumps(r,separators=(',',':'))+'\n')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--seed',type=int,required=True);p.add_argument('--mode',choices=['ordinary','exposure','rootnoise','both','root'],required=True);p.add_argument('--out',required=True);main(p.parse_args())
