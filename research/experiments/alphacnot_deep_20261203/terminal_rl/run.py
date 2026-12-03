"""On-policy terminal-only group score-function continuation, T1 vs T4."""
import os
os.environ['JAX_PLATFORMS']='cpu';os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['VECLIB_MAXIMUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
from pathlib import Path
import sys,json,hashlib,time,numpy as np
P=Path(__file__).resolve().parent;T=P.parent/'training';sys.path.insert(0,str(T))
import pilot as pp
import jax,jax.numpy as jnp
B=16;G=8;R=B*G;H=100;STEPS=64;CHUNK=1024;SEED=45240;GAMMA=.99;LR=4e-5
pow2=jnp.asarray(1<<np.arange(25,dtype=np.int32))
def pack(m):return m.reshape(-1,25)@pow2
def unpack(s):return pp.mat(s).reshape(-1,5,5).astype(np.int32)
def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def train(params,roots,forbidden,temp):
 pi=params['pi'];m=jax.tree.map(jnp.zeros_like,pi);v=jax.tree.map(jnp.zeros_like,pi);t0=time.time();hist=[];updates=0
 @jax.jit
 def forward(p,mat,key):
  logits=pp.net(p,mat);ls=jax.nn.log_softmax(logits/temp);act=jax.random.categorical(key,logits/temp);return pp.action(mat,act),act,jnp.exp(ls[jnp.arange(R),act])
 @jax.jit
 def loss_grad(p,states,act,ww):
  def loss(a):return -jnp.sum(jax.nn.log_softmax(pp.net(a,states)/temp)[jnp.arange(CHUNK),act]*ww)/R
  return jax.value_and_grad(loss)(p)
 @jax.jit
 def step(p,g,m,v,n):
  return pp.adam(p,g,m,v,n,LR)
 forbidden=set(map(int,forbidden));nlogical=nphysical=ngradient=nphysicalgrad=0
 master=jax.random.PRNGKey(SEED)
 for i in range(STEPS):
  mm=jnp.asarray(unpack(np.repeat(roots[i],G)));done=np.zeros(R,bool);length=np.full(R,H,np.int16);success=np.zeros(R,bool);collision=np.zeros(R,bool)
  hist_s=np.zeros((R,H),np.uint32);hist_a=np.full((R,H),-1,np.int8);hist_p=np.zeros((R,H),np.float32)
  key=jax.random.fold_in(master,i)
  for t in range(H):
   key,sub=jax.random.split(key);cur=np.asarray(pack(mm),np.uint32);active=~done;nextm,ac,pr=forward(pi,mm,sub);ac=np.asarray(ac);pr=np.asarray(pr);ns=np.asarray(pack(nextm),np.uint32)
   hist_s[active,t]=cur[active];hist_a[active,t]=ac[active];hist_p[active,t]=pr[active]
   nlogical+=int(active.sum());nphysical+=R
   collision[active]|=np.array([int(s) in forbidden for s in ns[active]],bool)
   goal=ns==int(pp.ROOT);first=goal&active;length[first]=t+1;success|=first;done|=goal;mm=nextm
   if done.all():break
  for j in np.flatnonzero(success):assert pp.verify(unpack([roots[i,j//G]])[0],hist_a[j,:length[j]])
  # True discounted sums. Failed 100-move paths incur -1 on every move.
  returns=-(1-GAMMA**length.astype(float))/(1-GAMMA)+2*GAMMA**(length.astype(float)-1)*success
  ret=returns.reshape(B,G);mean=ret.mean(1,keepdims=True);std=ret.std(1,keepdims=True);valid=~collision.reshape(B,G).any(1);mixed=(std[:,0]>1e-12)
  weights=((ret-mean)/(std+1e-8)*valid[:,None]).astype(np.float32).ravel()
  mask=(hist_a>=0)&np.repeat((weights!=0)[:,None],H,axis=1);ss=hist_s[mask];aa=hist_a[mask];ww=np.repeat(weights[:,None],H,axis=1)[mask];ngradient+=len(ss)
  assert not any(int(s) in forbidden for s in ss)
  g=jax.tree.map(jnp.zeros_like,pi);ls=0.
  for start in range(0,len(ss),CHUNK):
   z=ss[start:start+CHUNK];ac=aa[start:start+CHUNK];wt=ww[start:start+CHUNK];n=len(z)
   ZZ=np.full(CHUNK,pp.ROOT,np.uint32);AC=np.zeros(CHUNK,np.int32);WW=np.zeros(CHUNK,np.float32);ZZ[:n]=z;AC[:n]=ac;WW[:n]=wt
   loss,grad=loss_grad(pi,jnp.asarray(unpack(ZZ)),jnp.asarray(AC),jnp.asarray(WW));ls+=float(loss);g=jax.tree.map(lambda a,b:a+b,g,grad);nphysicalgrad+=CHUNK
  if len(ss):
   pi,m,v=step(pi,g,m,v,jnp.array(updates));updates+=1
  assert np.isfinite(ls)
  hist.append(dict(states=hist_s,actions=hist_a,prob=hist_p,length=length,success=success,terminal_return=returns,advantage=weights,collision=collision,mixed_groups=mixed,group_valid=valid,loss=ls,steps=np.array(t+1)))
  if (i+1)%8==0:print('T',temp,'update',i+1,'mixed',int(mixed.sum()),'mean',length.mean(),'valid',int(valid.sum()),'loss',ls,'wall',round(time.time()-t0,1),flush=True)
  # Atomic incremental artifact to preserve diagnostics on interruption.
  if (i+1)%8==0:
   np.savez_compressed(P/f'T{temp}_train.npz',**{k:np.stack([h[k] for h in hist]) for k in hist[0]})
 h={k:np.stack([h[k] for h in hist]) for k in hist[0]};assert len(hist)==STEPS
 summary=dict(wall=time.time()-t0,proposals=STEPS*R,solved=int(h['success'].sum()),timeouts=int((~h['success']).sum()),collisions=int(h['collision'].sum()),valid_groups=int(h['group_valid'].sum()),mixed_groups=int(h['mixed_groups'].sum()),valid_mixed_groups=int((h['mixed_groups']&h['group_valid']).sum()),logical_policy_calls=nlogical,padded_policy_calls=nphysical,gradient_nonzero_weight_decisions=ngradient,padded_gradient_calls=nphysicalgrad,updates=updates,mean_length=float(h['length'].mean()),mean_native_return=float(h['terminal_return'].mean()),loss_first=float(h['loss'][0]),loss_last=float(h['loss'][-1]))
 return {'pi':pi,'V':params['V']},h,summary
def savepi(p,label):
 np.savez_compressed(P/f'{label}_policy.npz',**{k+'_'+z:np.asarray(v) for k,q in p['pi'].items() for z,v in q.items()})
def evaluate(p,roots,label):
 t=time.time();q=np.array(pp.exact(p,roots));opt=pp.dist[roots].astype(int);gl,gd,gs=pp.rollout(p,roots,0,1);tl,td,ts=pp.rollout(p,roots,4,50)
 out={}
 for name,ix in [('fresh',slice(0,100)),('gold',slice(100,200))]:
  out[name]=dict(n=100,native_q0_mean=float(q[ix,0].mean()),greedy_opt=int(((gl[ix,0]==opt[ix])&gd[ix,0]).sum()),T4_50_opt=int((((tl[ix]==opt[ix,None])&td[ix]).any(1)).sum()),greedy_solved=int(gd[ix,0].sum()),greedy_mean=float(gl[ix,0].mean()))
 np.savez_compressed(P/f'eval_{label}.npz',roots=roots,distance=opt,q=q,greedy_length=gl,greedy_solved=gd,greedy_seq=gs,T4_length=tl,T4_solved=td,T4_seq=ts)
 print('eval',label,out,round(time.time()-t,2),flush=True);return out
def rare(h,p,temp):
 # Offline exact shortest diagnostic only after both policies already trained.
 active=h['actions']>=0;st=h['states'][active];ac=h['actions'][active];pr=h['prob'][active];adv=np.repeat(h['advantage'][:,:,None],H,2)[active];nxt=np.empty_like(st)
 for ai,(u,v) in enumerate(pp.ACT):
  q=ac==ai;nxt[q]=st[q]^(((st[q]>>(u*5))&31)<<(v*5))
 valid=(pp.dist[nxt].astype(int)+1==pp.dist[st].astype(int));rare=(pr<.001)&valid;ss=st[rare];aa=ac[rare]
 probability=[]
 for x in np.array_split(ss,max(1,len(ss)//512)):
  if not len(x):continue
  l=np.asarray(pp.net(p['pi'],jnp.asarray(unpack(x))))/temp;z=np.exp(l.astype(float)-l.max(1,keepdims=True));probability.extend(z/z.sum(1,keepdims=True))
 end=np.array(probability)[np.arange(len(aa)),aa] if len(aa) else np.array([])
 np.savez_compressed(P/f'T{temp}_rare.npz',state=ss,action=aa,pre=pr[rare],advantage=adv[rare],final=end)
 return dict(rare_descending=int(rare.sum()),rare_positive=int((adv[rare]>0).sum()),rare_nonzero=int((adv[rare]!=0).sum()),median_pre=float(np.median(pr[rare])) if len(aa) else None,median_final=float(np.median(end)) if len(aa) else None,median_ratio=float(np.median(end/pr[rare])) if len(aa) else None)
def main():
 t=time.time();data=np.load(T/'pilot_data.npz',allow_pickle=False);roots=data['candidate_reset_roots'][:STEPS,:B];evalroots=data['eval_roots'];forbidden=data['forbidden'];assert not set(roots.ravel())&set(forbidden)
 w,meta=pp.b.read_checkpoint(pp.R/'trained_models/Card_5/identity-mix/alphacnot_5ALL_id.pkl',5);base=jax.tree.map(jnp.asarray,w)
 assert np.allclose(np.asarray(pp.net(base['pi'],jnp.asarray(unpack(roots[0])))),pp.b.forward(w['pi'],pp.mat(roots[0])),atol=5e-5,rtol=5e-5)
 policies={'initial':base};hist={};trainstats={}
 for temp in (1,4):
  label=f'T{temp}';p,h,s=train(base,roots,forbidden,temp);savepi(p,label);policies[label]=p;hist[temp]=h;trainstats[label]=s
  print('train_summary',label,s,flush=True)
  (P/f'{label}_summary.json').write_text(json.dumps(s,indent=2))
 # Absolutely no evaluation before both arms finish.
 evals={k:evaluate(p,evalroots,k) for k,p in policies.items()};raw={f'T{T}':rare(h,policies[f'T{T}'],T) for T,h in hist.items()}
 (P/'results.json').write_text(json.dumps(dict(meta=meta,jax=jax.__version__,numpy=np.__version__,scope='matched known score-function terminal RL, no MCTS/teacher',source_sha256=digest(__file__),source_data_sha256=digest(T/'pilot_data.npz'),seed=SEED,train=trainstats,eval=evals,rare=raw,wall=time.time()-t),indent=2))
if __name__=='__main__':main()
