from replay import *
def main():
 temp=4;w,meta=pp.b.read_checkpoint(pp.R/'trained_models/Card_5/identity-mix/alphacnot_5ALL_id.pkl',5);pi=jax.tree.map(jnp.asarray,w['pi']);m=jax.tree.map(jnp.zeros_like,pi);v=jax.tree.map(jnp.zeros_like,pi);updates=0
 h=np.load(P/'T4_train.npz',allow_pickle=False);res=json.load(gzip.open(P/'replay.json.gz','rt'))['result']['T4']['records']
 case=min([r for r in res if r['advantage']>1.5 and r['immediate']<r['pre_native'] and r['final']<r['pre_native']],key=lambda r:r['immediate']/r['pre_native'])
 assert (case['update'],case['trajectory'],case['tick'])==(10,83,0)
 U,J,K=case['update'],case['trajectory'],case['tick']
 @jax.jit
 def loss_grad(p,states,act,ww):
  def loss(a):return -jnp.sum(jax.nn.log_softmax(pp.net(a,states)/temp)[jnp.arange(CHUNK),act]*ww)/R
  return jax.value_and_grad(loss)(p)
 def grad(pi,st,ac,adv,mask):
  ss=st[mask];aa=ac[mask];ww=np.repeat(adv[:,None],H,1)[mask];g=jax.tree.map(jnp.zeros_like,pi);ls=0
  for start in range(0,len(ss),CHUNK):
   z=ss[start:start+CHUNK];a=aa[start:start+CHUNK];wt=ww[start:start+CHUNK];n=len(z);ZZ=np.full(CHUNK,pp.ROOT,np.uint32);AC=np.zeros(CHUNK,np.int32);WW=np.zeros(CHUNK,np.float32);ZZ[:n]=z;AC[:n]=a;WW[:n]=wt;loss,gg=loss_grad(pi,jnp.asarray(unpack(ZZ)),jnp.asarray(AC),jnp.asarray(WW));ls+=float(loss);g=jax.tree.map(lambda a,b:a+b,g,gg)
  return ls,g
 for i in range(U):
  st=h['states'][i];ac=h['actions'][i];adv=h['advantage'][i];mask=(ac>=0)&np.repeat((adv!=0)[:,None],H,1);loss,g=grad(pi,st,ac,adv,mask);assert abs(loss-h['loss'][i])<1e-6
  if mask.any():pi,m,v=pp.adam(pi,g,m,v,jnp.array(updates),LR);updates+=1
 st=h['states'][U];ac=h['actions'][U];adv=h['advantage'][U];mask=(ac>=0)&np.repeat((adv!=0)[:,None],H,1);j=np.arange(R)[:,None];k=np.arange(H)[None,:];trj=j==J;grp=j//G==J//G;tok=trj&(k==K);ss=jnp.asarray(unpack([case['state']]));ai=case['action']
 def logp(p,t):return jax.nn.log_softmax(pp.net(p,ss)/t)[0,ai]
 pre=float(jnp.exp(logp(pi,1)));assert abs(pre-case['pre_native'])<1e-10
 g1=jax.grad(lambda p:logp(p,1))(pi);g4=jax.grad(lambda p:logp(p,4))(pi)
 out={}
 grads={}
 root=np.array([case['state']],np.uint32);root_q_pre=pp.exact({'pi':pi,'V':jax.tree.map(jnp.asarray,w['V'])},root)[0][0]
 for name,z in [('only_token',tok),('rest_trajectory',trj&~tok),('all_trajectory',trj),('other_same_group',grp&~trj),('whole_group',grp),('other_groups',~grp),('full_batch',np.ones(mask.shape,bool)),('zero',np.zeros(mask.shape,bool))]:
  ls,g=grad(pi,st,ac,adv,mask&z);grads[name]=g
  # accumulation direction in score units before adaptive optimizer
  dot=lambda h:-sum(float(jnp.vdot(x,y)) for x,y in zip(jax.tree.leaves(h),jax.tree.leaves(g)))
  new,_,_=pp.adam(pi,g,m,v,jnp.array(updates),LR);n=float(jnp.exp(logp(new,1)))
  qroot=pp.exact({'pi':new,'V':jax.tree.map(jnp.asarray,w['V'])},root)[0][0] if name in ('full_batch','zero','only_token','whole_group') else None
  out[name]=dict(root_q0=qroot,calls=int((mask&z).sum()),dlogp1_neg_grad=dot(g1),dlogp4_neg_grad=dot(g4),post_p1=n,ratio=n/pre,loss=ls)
 assert abs(out['full_batch']['post_p1']-case['immediate'])<1e-9
 full=grads['full_batch'];pieces=jax.tree.map(lambda a,b,c,d:a+b+c+d,grads['only_token'],grads['rest_trajectory'],grads['other_same_group'],grads['other_groups']);err=max(float(jnp.max(jnp.abs(x-y))) for x,y in zip(jax.tree.leaves(full),jax.tree.leaves(pieces)))
 (P/'interference.json').write_text(json.dumps(dict(case=case,root_q0_pre=root_q_pre,group_lengths=h['length'][U,(J//G)*G:(J//G+1)*G].tolist(),components=out,max_gradient_sum_error=err),indent=2));print(json.dumps(out,indent=2))
if __name__=='__main__':main()
