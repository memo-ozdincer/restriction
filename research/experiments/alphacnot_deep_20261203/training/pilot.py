"""Controlled current-source exploration-scale continuation; no Gold targets."""
import os
os.environ['JAX_PLATFORMS']='cpu';os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['VECLIB_MAXIMUM_THREADS']='1'
from pathlib import Path
import sys,json,hashlib,functools,time,numpy as np
P=Path(__file__).resolve().parent;OLD=P.parents[1]/'standard_discovery_20261203/circuits';sys.path.insert(0,str(OLD))
from alpha_mcts import net,action,verify,N,ACT,G,I
from alpha5_access import moves,dist,mat,ROOT,state
import alpha_access as b
import jax,jax.numpy as jnp,mctx
from jax.scipy.special import xlogy
B=64;STEPS=64;SIMS=50;SC=[1.,4.,8.];SEED=45230;EVAL_SEED=45231;R=b.R;GAMMA=.99
pow2=jnp.asarray(1<<np.arange(25,dtype=np.int32))

def pack(x):return np.asarray(x,dtype=np.uint32).reshape(-1,25)@(1<<np.arange(25,dtype=np.uint32))
def packj(x):return x.reshape(-1,25)@pow2
def roots(rng,k,exclude):
 a=[];gen=0
 while len(a)<k:
  x=int(ROOT)
  for ai in rng.integers(G,size=25):
   i,j=ACT[ai];x^=((x>>(5*i))&31)<<(5*j)
  gen+=1
  if x not in exclude and x!=ROOT:a.append(x)
 return np.array(a,np.uint32),gen

def reset_tensor(gold):
 test,_=roots(np.random.default_rng(EVAL_SEED),100,set(gold));assert len(set(test))==100
 train,raw=roots(np.random.default_rng(SEED),(STEPS+1)*B,set(gold)|set(test));train=train.reshape(STEPS+1,B)
 forbidden=np.array(sorted(set(gold)|set(test)),np.int32);assert not set(train.flatten())&set(forbidden)
 return train,test,forbidden,raw

def recurrent(params,key,acts,env):
 m,ops=env;m=action(m,acts);ops+=1;goal=(m==I).all((1,2));done=goal|(ops>=100);reward=jnp.where(goal,1.,-1.);v=net(params['V'],m)[:,0];prior=net(params['pi'],m)
 return mctx.RecurrentFnOutput(reward=reward,discount=(~done)*GAMMA,prior_logits=prior,value=v),(m,ops)

def search(p,key,m,ops,scale):
 root=mctx.RootFnOutput(prior_logits=net(p['pi'],m),value=net(p['V'],m)[:,0],embedding=(m,ops));return mctx.gumbel_muzero_policy(params=p,rng_key=key,root=root,recurrent_fn=recurrent,num_simulations=SIMS,max_depth=None,max_num_considered_actions=G,gumbel_scale=scale,qtransform=functools.partial(mctx.qtransform_completed_by_mix_value,value_scale=.1,maxvisit_init=50.,use_mixed_value=True,rescale_values=True,epsilon=1e-8))

def adam(params,g,m,v,t,lr):
 m=jax.tree.map(lambda a,g:.9*a+.1*g,m,g);v=jax.tree.map(lambda a,g:.99*a+.01*g*g,v,g)
 p=jax.tree.map(lambda x,a,b:x-lr*(a/(1-.9**(t+1)))/(jnp.sqrt(b/(1-.99**(t+1)))+1e-5)-1e-6*x,params,m,v)
 return p,m,v

def loss(p,m,pi_target,V_target):
 logits=net(p['pi'],m);v=net(p['V'],m)[:,0];kl=jnp.sum(xlogy(pi_target,pi_target)-pi_target*jax.nn.log_softmax(logits),axis=1)
 return jnp.mean(kl+(V_target-v)**2)

def train_arm(base_params,train,forbidden,scale):
 target=base_params['V'];m=jax.tree.map(jnp.zeros_like,base_params);v=jax.tree.map(jnp.zeros_like,base_params);matrices=jnp.asarray(mat(train.flatten()).reshape(STEPS+1,B,5,5).astype(np.int32));forbidden=jnp.asarray(forbidden);keys=jax.random.split(jax.random.PRNGKey(SEED+10),STEPS)
 @jax.jit
 def step(p,m,v,env,t,key,reset):
  mats,ops=env;out=search({'pi':p['pi'],'V':target},key,mats,ops,scale);a=out.action;pi=out.action_weights;vtarget=out.search_tree.qvalues(jnp.full(B,out.search_tree.ROOT_INDEX))[jnp.arange(B),a];l,g=jax.value_and_grad(loss)(p,mats,pi,vtarget)
  pp,mp,vp=adam(p['pi'],g['pi'],m['pi'],v['pi'],t,4e-5);pv,mv,vv=adam(p['V'],g['V'],m['V'],v['V'],t,1e-4)
  nm=action(mats,a);no=ops+1;goal=(nm==I).all((1,2));timeout=no>=100;collision=jnp.any(packj(nm)[:,None]==forbidden[None,:],1);done=goal|timeout|collision;newenv=(jnp.where(done[:,None,None],reset,nm),jnp.where(done,0,no))
  rec={'states':packj(mats),'next':packj(nm),'action':a,'goal':goal,'timeout':timeout,'collision':collision,'length':no,'loss':l,'pi_target':pi,'logits':net(p['pi'],mats),'vtarget':vtarget}
  return {'pi':pp,'V':pv},{'pi':mp,'V':mv},{'pi':vp,'V':vv},newenv,rec
 p=base_params;env=(matrices[0],jnp.zeros(B,jnp.int32));history=[];start=time.time()
 for i in range(STEPS):
  p,m,v,env,r=step(p,m,v,env,jnp.array(i),keys[i],matrices[i+1]);history.append(jax.tree.map(np.asarray,r))
  assert np.isfinite(history[-1]['loss'])
  if (i+1)%16==0:print('train',scale,i+1,history[-1]['loss'],round(time.time()-start,2),flush=True)
 h={k:np.stack([r[k] for r in history]) for k in history[0]};assert not set(h['states'].flatten())&set(np.asarray(forbidden))
 return p,h,time.time()-start

def union(roots):
 s=list(map(int,roots));seen=set(s);i=0
 while i<len(s):
  x=s[i];i+=1
  for y in moves([x])[0]:
   if dist[y]+1==dist[x] and int(y) not in seen:s.append(int(y));seen.add(int(y))
 return np.array(sorted(s,key=lambda x:int(dist[x])),np.uint32)

def exact(params,roots):
 ss=union(roots);d=dist[ss].astype(int);lookup={int(s):i for i,s in enumerate(ss)};T=np.array([[lookup.get(int(y),i) for y in row] for i,row in enumerate(moves(ss))],int);logits=np.concatenate([np.asarray(net(params['pi'],jnp.asarray(mat(x).reshape(-1,5,5)))) for x in np.array_split(ss,max(1,len(ss)//512))]);p=np.exp(logits.astype(float)-logits.max(1,keepdims=True));p/=p.sum(1,keepdims=True);q,pre,_,_,_,_=b.exact_dp(p,T,d);return q[[lookup[int(x)] for x in roots]].tolist()

def rollout(params,roots,T,n_rep):
 M0=jnp.asarray(mat(np.repeat(roots,n_rep)).reshape(-1,5,5).astype(np.int32));B0=len(M0);rid=jnp.arange(B0)
 @jax.jit
 def one(m,key):
  logits=net(params['pi'],m);g=jnp.argmax(logits,axis=1);a=g if T==0 else jax.random.categorical(key,logits/T)
  if T: a=jnp.where((rid%n_rep)==0,g,a)
  return action(m,a),a
 m=M0;done=np.zeros(B0,bool);length=np.full(B0,100);seq=np.full((B0,100),-1,np.int8);key=jax.random.PRNGKey(EVAL_SEED+10)
 for t in range(100):
  key,sub=jax.random.split(key);m,aa=one(m,sub);goal=np.asarray((m==I).all((1,2)));seq[~done,t]=np.asarray(aa)[~done];first=goal&~done;length[first]=t+1;done|=goal
  if done.all():break
 arr=np.asarray(M0)
 for i in np.flatnonzero(done):assert verify(arr[i],seq[i,:length[i]])
 return length.reshape(-1,n_rep),done.reshape(-1,n_rep),seq.reshape(len(roots),n_rep,100)

def mcts_eval(params,roots):
 M0=jnp.asarray(mat(roots).reshape(-1,5,5).astype(np.int32));B0=len(M0)
 @jax.jit
 def one(m,key,t):
  out=search(params,key,m,jnp.full(B0,t,dtype=jnp.int32),1.);return action(m,out.action),out.action
 m=M0;done=np.zeros(B0,bool);length=np.full(B0,100);seq=np.full((B0,100),-1,np.int8);key=jax.random.PRNGKey(EVAL_SEED+20)
 for t in range(100):
  key,sub=jax.random.split(key);m,a=one(m,sub,jnp.array(t));goal=np.asarray((m==I).all((1,2)));seq[~done,t]=np.asarray(a)[~done];first=goal&~done;length[first]=t+1;done|=goal
  if done.all():break
 for i in np.flatnonzero(done):assert verify(np.asarray(M0[i]),seq[i,:length[i]])
 return length,done,seq

def evaluate(params,roots,label):
 t=time.time();q=np.array(exact(params,roots));opt=dist[roots].astype(int);gl,gd,gs=rollout(params,roots,0,1);tl,td,ts=rollout(params,roots,4,50);ml,md,ms=mcts_eval(params,roots)
 res={}
 for name,ix in [('fresh',slice(0,100)),('gold',slice(100,200))]:
  res[name]={'n':100,'native_q0_mean':float(q[ix,0].mean()),'greedy_opt':int(((gl[ix,0]==opt[ix])&gd[ix,0]).sum()),'T4_50_opt':int((((tl[ix]==opt[ix,None])&td[ix]).any(1)).sum()),'mcts50_opt':int(((ml[ix]==opt[ix])&md[ix]).sum()),'greedy_solved':int(gd[ix,0].sum()),'mcts_solved':int(md[ix].sum()),'greedy_mean':float(gl[ix,0].mean()),'mcts_mean':float(ml[ix].mean())}
 np.savez_compressed(P/f'eval_{label}.npz',roots=roots,distance=opt,q=q,greedy_length=gl,greedy_solved=gd,greedy_seq=gs,T4_length=tl,T4_solved=td,T4_seq=ts,mcts_length=ml,mcts_solved=md,mcts_seq=ms)
 print('eval',label,res,round(time.time()-t,2),flush=True);return res

def main():
 start=time.time();file=R/'trained_models/Card_5/identity-mix/alphacnot_5ALL_id.pkl';w,meta=b.read_checkpoint(file,5);params=jax.tree.map(jnp.asarray,w);gold=np.array([pack(np.load(R/f'Gold Matrices/Card_5/matrix_{i:03}.npy',allow_pickle=False)[None])[0] for i in range(100)],np.uint32);train,test,forbidden,raw=reset_tensor(gold);testroots=np.concatenate([test,gold]);results={};summaries={};hist={}
 assert np.allclose(np.asarray(net(params['pi'],jnp.asarray(mat(test[:10]).reshape(-1,5,5)))),b.forward(w['pi'],mat(test[:10])),atol=5e-5,rtol=5e-5)
 np.savez_compressed(P/'pilot_data.npz',candidate_reset_roots=train,eval_roots=testroots,forbidden=forbidden)
 # Train all three arms before looking at ANY evaluation outcomes.
 ws={'initial':params}
 for scale in SC:
  label=f'G{int(scale)}';p,h,wall=train_arm(params,train,forbidden,scale);ws[label]=p;np.savez_compressed(P/f'{label}_train.npz',**h)
  summaries[label]={'wall':wall,'n_decisions':B*STEPS,'search_transitions':B*STEPS*SIMS,'goal_count':int(h['goal'].sum()),'timeout_count':int(h['timeout'].sum()),'collision_count':int(h['collision'].sum()),'completed_length_mean':float(h['length'][h['goal']].mean()),'loss_first':float(h['loss'][0]),'loss_last':float(h['loss'][-1])}
  print('training summary',label,summaries[label],flush=True)
 for label,p in ws.items():results[label]=evaluate(p,testroots,label)
 (P/'pilot_results.json').write_text(json.dumps(dict(meta=meta,scope='current-source mixed reward controlled continuation, no historical exact reproduction',jax=jax.__version__,mctx=mctx.__version__,np=np.__version__,backend=jax.default_backend(),candidate_raw_draws=raw,seed=SEED,eval_seed=EVAL_SEED,training=summaries,eval=results,wall=time.time()-start),indent=2))
if __name__=='__main__':main()
