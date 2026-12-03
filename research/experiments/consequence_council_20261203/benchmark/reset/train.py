import os
from pathlib import Path
import numpy as np,json,time,argparse,hashlib,collections
P=Path(__file__).resolve().parent
B=16;G=4096;R=B*G;H=6;NSTEP=320;LR=4e-5;SEED=2912306
MODES=('ordinary','T4','reset-all','reset-head','fresh')
def init(w,mode,seed=SEED):
 q={k:v.copy() for k,v in w.items()}
 rng=np.random.default_rng(seed+1)
 if mode=='fresh':
  for k,x in q.items():
   if k.endswith('/b'):x.fill(0)
   else:
    # Haiku default fan-in truncated normal corrected for truncation.
    z=rng.normal(size=x.shape)
    bad=np.abs(z)>2
    while bad.any():z[bad]=rng.normal(size=int(bad.sum()));bad=np.abs(z)>2
    x[:]=z/(np.sqrt(x.shape[0])*.8796256610342398)
 if mode.startswith('reset') or mode=='fresh':
  q['linear_9/w'].fill(0);q['linear_9/b'].fill(0)
 return q
def kn(k):return 'linear' if k==0 else 'linear_'+str(k)
def elu(x):
 z=x.copy();m=z<0;z[m]=np.expm1(z[m]);return z
def ed(y):return np.where(y>0,1.,y+1.).astype('f')
def trunk(w,x,tape=False):
 h=[]
 for k in (0,3,6):
  a=kn(k);b=kn(k+1);c=kn(k+2);s=x@w[a+'/w']+w[a+'/b'];u=elu(s);v=elu(u@w[b+'/w']+w[b+'/b']);y=elu(v@w[c+'/w']+w[c+'/b']+s)
  if tape:h.append((k,x,u,v,y))
  x=y
 return (x,h) if tape else x
def logits(w,x):
 r=trunk(w,x);return r@w['linear_9/w']+w['linear_9/b']
def prob(z,temp=1):
 y=(z/temp).astype(np.float64);y-=y.max(1,keepdims=True);y=np.exp(y);y/=y.sum(1,keepdims=True);return y
def backward(w,x,g,hidden=None,head_only=False):
 if head_only:
  f=hidden;tape=[]
 else:f,tape=trunk(w,x,True)
 grads={'linear_9/w':f.T@g,'linear_9/b':g.sum(0)}
 if head_only:return grads
 g=g@w['linear_9/w'].T
 for k,x,u,v,y in reversed(tape):
  a,b,c=map(kn,(k,k+1,k+2));t=g*ed(y)
  grads[c+'/w']=v.T@t;grads[c+'/b']=t.sum(0);gv=(t@w[c+'/w'].T)*ed(v)
  grads[b+'/w']=u.T@gv;grads[b+'/b']=gv.sum(0);gu=(gv@w[b+'/w'].T)*ed(u)+t
  grads[a+'/w']=x.T@gu;grads[a+'/b']=gu.sum(0);g=gu@w[a+'/w'].T
 return grads
def adam(w,grads,m,v,step):
 for k,g in grads.items():
  m[k]*=.9;m[k]+=.1*g;v[k]*=.99;v[k]+=.01*g*g
  w[k]-=LR*(m[k]/(1-.9**step))/(np.sqrt(v[k]/(1-.99**step))+1e-5)+1e-6*w[k]
def save(w,path):np.savez_compressed(path,**w)
def train(mode,steps,groupsize):
 global G,R
 G=groupsize;R=B*G
 t0=time.monotonic();d=np.load(P/'train.npz');X=d['states'];T=d['T'];train_ids=d['train'];bd=d['budget'];forbid=np.zeros(len(X),bool);forbid[d['forbid']]=True;goal=int(d['goal']);base=dict(np.load(P/'weights.npz'));w=init(base,mode);startdir=P/mode;startdir.mkdir(exist_ok=True)
 save(w,startdir/'initial.npz');m={k:np.zeros_like(v) for k,v in w.items()};v={k:np.zeros_like(v) for k,v in w.items()};temp=4 if mode=='T4' else 1;frozen=mode=='reset-head';hidden=trunk(w,X) if frozen else None
 # Raw legal actions per proposal; -1 means inactive. State path independently reconstructable from saved roots.
 acts=np.lib.format.open_memmap(startdir/'raw_actions.npy',mode='w+',dtype=np.int8,shape=(steps,B,G,H))
 rootmat=np.empty((steps,B),np.int32);rootbud=np.empty((steps,B),np.int8);summary=[];witness=[];opt=0;nlogical=nunique=nbwd=0
 for it in range(steps):
  rng=np.random.default_rng(SEED+it);take=rng.integers(len(train_ids),size=B);roots=train_ids[take];budget=bd[take];rootmat[it]=roots;rootbud[it]=budget
  # Precompute actual logits once per state and optimizer epoch. Full table contains only policy evaluations,
  # no target labels or reward values. Logical calls counted separately; all 20,160 forward rows charged.
  z=hidden@w['linear_9/w']+w['linear_9/b'] if frozen else logits(w,X)
  pp=prob(z,temp);cdf=np.cumsum(pp,axis=1);cdf[:,-1]=1
  cur=np.repeat(roots,G);limits=np.repeat(budget,G);valid=np.ones(R,bool);success=np.zeros(R,bool);done=np.zeros(R,bool)
  st=np.full((R,H),-1,np.int32);ac=np.full((R,H),-1,np.int8);pr=np.zeros((R,H),np.float32)
  # Fixed common draws per step and rollout, even if already terminated.
  for tick in range(H):
   U=rng.random(R);ii=np.flatnonzero(~done & (tick<limits));ss=cur[ii];a=(U[ii,None]>cdf[ss]).sum(1);nxt=T[ss,a];st[ii,tick]=ss;ac[ii,tick]=a;pr[ii,tick]=pp[ss,a];cur[ii]=nxt
   valid[ii]&=~forbid[nxt];hit=nxt==goal;success[ii]|=hit;done[ii]|=hit
  acts[it]=ac.reshape(B,G,H);active=ac>=0;logical=int(active.sum());nlogical+=logical;nunique+=len(X)
  ss=success.reshape(B,G);vv=valid.reshape(B,G);nr=vv.sum(1);hit=(ss&vv).sum(1);mu=hit/np.maximum(nr,1);std=np.sqrt(mu*(1-mu));mixed=(hit>0)&(hit<nr)
  adv=((ss-mu[:,None])/(std[:,None]+1e-8)*vv*mixed[:,None]).astype('f').ravel()
  use=active&(adv[:,None]!=0);states=st[use];actions=ac[use];weights=np.broadcast_to(adv[:,None],ac.shape)[use]
  count=np.zeros((len(X),12),np.float32);np.add.at(count,(states,actions),weights)
  members=np.flatnonzero(np.any(count!=0,axis=1));tot=count[members].sum(1,keepdims=True);g=((pp[members]*tot-count[members])/(R*temp)).astype('f')
  if len(members):
   assert not forbid[members].any();grads=backward(w,X[members],g,hidden[members] if frozen else None,frozen);opt+=1;adam(w,grads,m,v,opt);nbwd+=len(members)
  for j in range(B):
   # fixed first proposal, first valid success, first invalid success, if present. Always preserve raw actual path.
   ids=[j*G]
   ii=np.flatnonzero(ss[j]&vv[j]);jj=np.flatnonzero(ss[j]&~vv[j])
   if len(ii):ids.append(j*G+int(ii[0]))
   if len(jj):ids.append(j*G+int(jj[0]))
   for k in sorted(set(ids)):
    witness.append(dict(update=it,group=j,root=int(roots[j]),budget=int(budget[j]),rollout=k-j*G,states=st[k].tolist(),actions=ac[k].tolist(),sample_prob=pr[k].tolist(),success=bool(success[k]),valid=bool(valid[k]),advantage=float(adv[k])))
  summary.append(dict(update=it,roots=roots.tolist(),budget=budget.tolist(),success=ss.sum(1).tolist(),valid_success=hit.tolist(),valid=nr.tolist(),mixed=mixed.tolist(),logical=logical,backward_states=len(members),opt_updates=opt,train_mean_q=float(mu.mean()),seconds=time.monotonic()-t0))
  if it%20==0 or it==steps-1:
   print(mode,it+1,'success',sum(hit),'mixed',sum(mixed),'total',sum(sum(r['valid_success']) for r in summary),'opt',opt,'sec',round(time.monotonic()-t0,2),flush=True)
   save(w,startdir/'latest.npz');(startdir/'summary.json').write_text(json.dumps(dict(mode=mode,steps=steps,groupsize=G,rows=summary,logical=nlogical,actual_policy_rows=nunique,backward_states=nbwd,updates=opt,wall=time.monotonic()-t0)))
   import gzip
   with gzip.GzipFile(startdir/'witness.json.gz','wb',mtime=0) as f:f.write(json.dumps(witness,separators=(',',':')).encode())
  if (it+1)%80==0:save(w,startdir/f'checkpoint-{it+1}.npz')
 acts.flush();np.savez_compressed(startdir/'roots.npz',roots=rootmat,budgets=rootbud)
 save(w,startdir/'final.npz')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=MODES);p.add_argument('--steps',type=int,default=NSTEP);p.add_argument('--groupsize',type=int,default=4096);a=p.parse_args();train(a.mode,a.steps,a.groupsize)
