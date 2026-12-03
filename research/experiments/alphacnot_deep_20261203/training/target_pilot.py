"""Matched offline target experiment on immutable G8 trajectories."""
from rare_replay import *
from pilot_audit import validation_search
import pilot
from pilot_audit import run_validation
pilot.mcts_eval=run_validation

def main():
 start=time.time();h=np.load(P/'G8_train.npz');w,_=b.read_checkpoint(R/'trained_models/Card_5/identity-mix/alphacnot_5ALL_id.pkl',5);base=jax.tree.map(jnp.asarray,w)
 success=np.zeros((STEPS,B),bool);ret=np.full((STEPS,B),np.nan)
 for j in range(B):
  start_t=0
  for t in range(STEPS):
   if h['goal'][t,j]:
    for k in range(start_t,t+1):
     n=t-k
     ret[k,j]=-(1-GAMMA**n)/(1-GAMMA)+GAMMA**n;success[k,j]=True
    start_t=t+1
   elif h['timeout'][t,j] or h['collision'][t,j]:start_t=t+1
 better=success&(ret>h['vtarget']);actions=np.eye(G,dtype=np.float32)[h['action']]
 targets={'original':h['pi_target'],'success':np.where(success[...,None],.75*h['pi_target']+.25*actions,h['pi_target']),'better':np.where(better[...,None],.75*h['pi_target']+.25*actions,h['pi_target'])}
 old=np.load(P/'pilot_data.npz')['eval_roots'];exclude=set(old)|set(h['states'].flatten());fresh,_=roots(np.random.default_rng(45232),100,exclude);assert len(set(fresh))==100
 np.savez_compressed(P/'target_pilot_masks.npz',success=success,better=better,remaining_return=ret,fresh=fresh)
 @jax.jit
 def update(p,m,v,t,x,pi,y):
  l,g=jax.value_and_grad(loss)(p,x,pi,y);a=net(p['pi'],x)
  pp,mp,vp=adam(p['pi'],g['pi'],m['pi'],v['pi'],t,4e-5);pv,mv,vv=adam(p['V'],g['V'],m['V'],v['V'],t,1e-4)
  return {'pi':pp,'V':pv},{'pi':mp,'V':mv},{'pi':vp,'V':vv},l,a,net(pp,x)
 def probs(a):
  a=np.asarray(a,dtype=float);z=np.exp(a-a.max(-1,keepdims=True));return z/z.sum(-1,keepdims=True)
 native=np.take_along_axis(probs(h['logits']),h['action'][...,None],axis=2)[...,0];rare=(native<.001)&(dist[h['next']].astype(int)==dist[h['states']].astype(int)-1);ii,jj=np.where(rare);ss=h['states'][ii,jj];aa=h['action'][ii,jj]
 out={'coverage':{'decisions':STEPS*B,'completed_episodes':int(h['goal'].sum()),'completed_states':int(success.sum()),'better_states':int(better.sum()),'rare_opt_states':int(rare.sum()),'rare_success':int((rare&success).sum()),'rare_better':int((rare&better).sum())},'results':{}}
 for name,target in targets.items():
  p=base;m=jax.tree.map(jnp.zeros_like,base);v=jax.tree.map(jnp.zeros_like,base);before=np.zeros(len(ii));after=before.copy()
  for t in range(STEPS):
   x=mat(h['states'][t]).reshape(B,5,5).astype(np.int32);p,m,v,l,a,new=update(p,m,v,jnp.array(t),jnp.asarray(x),jnp.asarray(target[t]),jnp.asarray(h['vtarget'][t]));idx=np.flatnonzero(ii==t);before[idx]=probs(a)[jj[idx],aa[idx]];after[idx]=probs(new)[jj[idx],aa[idx]]
   if name=='original':assert np.array_equal(np.asarray(a),h['logits'][t]) and float(l)==float(h['loss'][t])
  final=probs(net(p['pi'],jnp.asarray(mat(ss).reshape(-1,5,5))))[np.arange(len(ii)),aa]
  diagnostics={}
  for grp,mask in [('all',np.ones(len(ii),bool)),('success',success[ii,jj]),('better',better[ii,jj])]:
   diagnostics[grp]=dict(n=int(mask.sum()),before=stats(before[mask]),after=stats(after[mask]),final=stats(final[mask]),immediate_ratio=stats(after[mask]/before[mask]),final_over_original_pre=stats(final[mask]/native[ii,jj][mask]),final_gt_original_pre=int((final[mask]>native[ii,jj][mask]).sum()))
  np.savez_compressed(P/f'target_{name}_rare.npz',i=ii,j=jj,state=ss,action=aa,before=before,after=after,final=final,target=target[ii,jj,aa])
  ev=evaluate(p,np.concatenate([old,fresh]),'target_'+name)
  # evaluate() historical labels aggregate old Gold and new fresh; split properly from raw.
  q=np.load(P/f'eval_target_{name}.npz');r={}
  for bank,ix in [('old_fresh',slice(0,100)),('gold',slice(100,200)),('new_fresh',slice(200,300))]:
   r[bank]=dict(q0=float(q['q'][ix,0].mean()),greedy_opt=int(((q['greedy_length'][ix,0]==q['distance'][ix])&q['greedy_solved'][ix,0]).sum()),T4_opt=int((((q['T4_length'][ix]==q['distance'][ix,None])&q['T4_solved'][ix]).any(1)).sum()),mcts_opt=int(((q['mcts_length'][ix]==q['distance'][ix])&q['mcts_solved'][ix]).sum()))
  out['results'][name]=dict(diagnostics=diagnostics,eval=r);print(name,json.dumps(out['results'][name]),flush=True)
 out['wall']=time.time()-start;(P/'target_pilot.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':main()
