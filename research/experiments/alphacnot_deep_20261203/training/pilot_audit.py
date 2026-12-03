"""Replay raw search targets and correct validation-only terminal V masking."""
from pilot import *

def replay(base,log):
 p=base;m=jax.tree.map(jnp.zeros_like,base);v=jax.tree.map(jnp.zeros_like,base);ld=0.;pd=0.
 @jax.jit
 def update(p,m,v,t,x,pi,y):
  l,g=jax.value_and_grad(loss)(p,x,pi,y);a=net(p['pi'],x)
  pp,mp,vp=adam(p['pi'],g['pi'],m['pi'],v['pi'],t,4e-5);pv,mv,vv=adam(p['V'],g['V'],m['V'],v['V'],t,1e-4)
  return {'pi':pp,'V':pv},{'pi':mp,'V':mv},{'pi':vp,'V':vv},l,a
 for t in range(STEPS):
  x=mat(log['states'][t]).reshape(B,5,5).astype(np.int32);p,m,v,l,a=update(p,m,v,jnp.array(t),jnp.asarray(x),jnp.asarray(log['pi_target'][t]),jnp.asarray(log['vtarget'][t]));ld=max(ld,abs(float(l)-float(log['loss'][t])));pd=max(pd,float(np.max(np.abs(np.asarray(a)-log['logits'][t]))))
 assert pd<.01 and ld<.005,(pd,ld)
 return p,pd,ld

def validation_recurrent(params,key,acts,env):
 o,x=recurrent(params,key,acts,env);return o.replace(value=jnp.where(o.discount==0,0.,o.value)),x

def validation_search(params,key,m,ops):
 root=mctx.RootFnOutput(prior_logits=net(params['pi'],m),value=net(params['V'],m)[:,0],embedding=(m,ops));return mctx.gumbel_muzero_policy(params=params,rng_key=key,root=root,recurrent_fn=validation_recurrent,num_simulations=SIMS,max_depth=None,max_num_considered_actions=G,gumbel_scale=1.,qtransform=functools.partial(mctx.qtransform_completed_by_mix_value,value_scale=.1,maxvisit_init=50.,use_mixed_value=True,rescale_values=True,epsilon=1e-8))

def run_validation(params,roots):
 M0=jnp.asarray(mat(roots).reshape(-1,5,5).astype(np.int32));B0=len(M0)
 @jax.jit
 def one(m,key,t):
  out=validation_search(params,key,m,jnp.full(B0,t,dtype=jnp.int32));return action(m,out.action),out.action
 m=M0;done=np.zeros(B0,bool);length=np.full(B0,100);seq=np.full((B0,100),-1,np.int8);key=jax.random.PRNGKey(EVAL_SEED+20)
 for t in range(100):
  key,sub=jax.random.split(key);m,a=one(m,sub,jnp.array(t));goal=np.asarray((m==I).all((1,2)));seq[~done,t]=np.asarray(a)[~done];first=goal&~done;length[first]=t+1;done|=goal
  if done.all():break
 for i in np.flatnonzero(done):assert verify(np.asarray(M0[i]),seq[i,:length[i]])
 return length,done,seq

def main():
 start=time.time();data=np.load(P/'pilot_data.npz');rr=data['eval_roots'];w,meta=b.read_checkpoint(R/'trained_models/Card_5/identity-mix/alphacnot_5ALL_id.pkl',5);base=jax.tree.map(jnp.asarray,w);result={};opt=dist[rr].astype(int)
 for label in ('initial','G1','G4','G8'):
  p=base if label=='initial' else None;stats={}
  if p is None:
   h=np.load(P/f'{label}_train.npz');p,ld,pd=replay(base,h);stats['replay_max_logits_abs_error']=ld;stats['replay_max_loss_abs_error']=pd
   d=dist[h['states']].astype(int);dn=dist[h['next']].astype(int);dest=moves(h['states'].flatten()).reshape(STEPS,B,G);good=dist[dest].astype(int)==d[:,:,None]-1
   z=h['logits'].astype(float);probs=np.exp(z-z.max(2,keepdims=True));probs/=probs.sum(2,keepdims=True);chosen=probs[np.arange(STEPS)[:,None],np.arange(B),h['action']];optimal=dn==d-1;rare=chosen<.001;stats.update(rare_actions=int(rare.sum()),rare_optimal=int((rare&optimal).sum()),optimal_actions=int(optimal.sum()),optimal_target_mass=float((h['pi_target']*good).sum(2).mean()),optimal_native_mass=float((probs*good).sum(2).mean()),train_unique_states=len(np.unique(h['states'])))
  q=np.asarray(exact(p,rr));old=np.load(P/f'eval_{label}.npz');stats['reconstructed_q_max_abs_error']=float(np.max(np.abs(q-old['q'])));assert stats['reconstructed_q_max_abs_error']<.01
  lens,done,seq=run_validation(p,rr);stats['mcts50_fresh_opt']=int(((lens[:100]==opt[:100])&done[:100]).sum());stats['mcts50_gold_opt']=int(((lens[100:]==opt[100:])&done[100:]).sum());stats['same_sequence_as_original_mcts']=int(np.all(seq==old['mcts_seq'],axis=1).sum());stats['mcts50_solved']=int(done.sum());result[label]=stats;print(label,stats,flush=True);np.savez_compressed(P/f'corrected_mcts_{label}.npz',length=lens,done=done,seq=seq)
 (P/'pilot_audit.json').write_text(json.dumps(dict(results=result,wall=time.time()-start),indent=2))
if __name__=='__main__':main()
