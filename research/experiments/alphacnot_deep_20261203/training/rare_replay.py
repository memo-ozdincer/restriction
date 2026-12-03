"""Registered post hoc exact training replay (not additional training)."""
from pilot_audit import *
from collections import Counter

def stats(x):
 x=np.asarray(x,float)
 return dict(min=float(x.min()),q25=float(np.quantile(x,.25)),median=float(np.median(x)),q75=float(np.quantile(x,.75)),max=float(x.max()),mean=float(x.mean()))

def main():
 w,_=b.read_checkpoint(R/'trained_models/Card_5/identity-mix/alphacnot_5ALL_id.pkl',5);base=jax.tree.map(jnp.asarray,w)
 @jax.jit
 def update(p,m,v,t,x,pi,y):
  l,g=jax.value_and_grad(loss)(p,x,pi,y);a=net(p['pi'],x)
  pp,mp,vp=adam(p['pi'],g['pi'],m['pi'],v['pi'],t,4e-5);pv,mv,vv=adam(p['V'],g['V'],m['V'],v['V'],t,1e-4)
  return {'pi':pp,'V':pv},{'pi':mp,'V':mv},{'pi':vp,'V':vv},l,a,net(pp,x)
 def probs(a):
  a=np.asarray(a,dtype=float);z=np.exp(a-a.max(-1,keepdims=True));return z/z.sum(-1,keepdims=True)
 out={}
 for label in ('G4','G8'):
  log=np.load(P/f'{label}_train.npz');p=base;m=jax.tree.map(jnp.zeros_like,base);v=jax.tree.map(jnp.zeros_like,base)
  pre=probs(log['logits']);selected=np.take_along_axis(pre,log['action'][...,None],axis=2)[...,0];mask=(selected<.001)&(dist[log['next']].astype(int)==dist[log['states']].astype(int)-1)
  ii,jj=np.where(mask);ss=log['states'][ii,jj];aa=log['action'][ii,jj];target=log['pi_target'][ii,jj,aa];after=np.zeros(len(ii))
  for t in range(STEPS):
   x=mat(log['states'][t]).reshape(B,5,5).astype(np.int32);p,m,v,l,old,new=update(p,m,v,jnp.array(t),jnp.asarray(x),jnp.asarray(log['pi_target'][t]),jnp.asarray(log['vtarget'][t]))
   assert np.array_equal(np.asarray(old),log['logits'][t]);assert float(l)==float(log['loss'][t])
   idx=np.flatnonzero(ii==t);after[idx]=probs(new)[jj[idx],aa[idx]]
  final=probs(net(p['pi'],jnp.asarray(mat(ss).reshape(-1,5,5))))[np.arange(len(ii)),aa]
  rows=[]
  for k,(t,j,s,a) in enumerate(zip(ii,jj,ss,aa)):
   ti,ji=np.where(log['states']==s);match=log['action'][ti,ji]==a
   occurrences=[dict(update=int(x),batch=int(y),selected=int(log['action'][x,y]),p=float(pre[x,y,a]),target=float(log['pi_target'][x,y,a])) for x,y in zip(ti,ji)]
   rows.append(dict(update=int(t),batch=int(j),state=int(s),action=int(a),distance=int(dist[s]),pre=float(selected[t,j]),target=float(target[k]),post=float(after[k]),final=float(final[k]),repeated_state=int(len(ti)),repeated_state_action=int(match.sum()),occurrences=occurrences))
  before=selected[ii,jj]
  summary=dict(n=len(ii),teacher_zero=int((target==0).sum()),teacher_gt_pre=int((target>before).sum()),teacher_gt_01=int((target>.01).sum()),teacher_gt_10=int((target>.1).sum()),immediate_increase=int((after>before).sum()),final_increase=int((final>before).sum()),immediate_increase_final_below_pre=int(((after>before)&(final<before)).sum()),immediate_increase_final_below_post=int(((after>before)&(final<after)).sum()),repeated_states=sum(r['repeated_state']>1 for r in rows),repeated_same_action=sum(r['repeated_state_action']>1 for r in rows),pre=stats(before),target=stats(target),post=stats(after),final=stats(final),post_over_pre=stats(after/before),final_over_pre=stats(final/before))
  examples={name:rows[i] for name,i in [('max_teacher',np.argmax(target)),('min_teacher',np.argmin(target)),('max_immediate_gain',np.argmax(after-before))]}
  out[label]=dict(summary=summary,examples=examples,rows=rows);print(label,json.dumps(dict(summary=summary,examples=examples),indent=2),flush=True)
 (P/'rare_replay.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':main()
