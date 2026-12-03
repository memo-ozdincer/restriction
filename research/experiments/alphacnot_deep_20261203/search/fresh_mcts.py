import os
os.environ['JAX_PLATFORMS']='cpu';os.environ['OMP_NUM_THREADS']='1'
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent.parent/"standard_discovery_20261203/circuits"))
import alpha_access as base
import jax,jax.numpy as jnp,mctx,numpy as np,functools,itertools,json,time
from pathlib import Path
P=HERE;R=base.R;N=5;ACT=np.array(list(itertools.permutations(range(N),2)),np.int32);A=jnp.array(ACT);G=len(ACT);I=jnp.eye(N,dtype=jnp.int32)

def net(w,obs):
 x=obs.astype(jnp.float32).reshape(len(obs),N*N)
 def linear(x,k):
  q=w['linear' if k==0 else 'linear_'+str(k)];return x@q['w']+q['b']
 for k in (0,3,6):
  s=linear(x,k);x=jax.nn.elu(s);x=jax.nn.elu(linear(x,k+1));x=jax.nn.elu(linear(x,k+2)+s)
 return linear(x,9)
def action(matrix,acts):
 idx=jnp.arange(len(matrix));i,j=A[acts].T;return matrix.at[idx,j].set((matrix[idx,j]+matrix[idx,i])%2)
def verify(mat,seq):
 truth=[sum((sum(int(mat[i,j])*((x>>j)&1) for j in range(N))%2)<<i for i in range(N)) for x in range(1<<N)]
 for a in seq:
  i,j=ACT[a];truth=[v^(((v>>i)&1)<<j) for v in truth]
 return truth==list(range(1<<N))
def main():
 t0=time.time();gold=((np.load(P/'fresh_roots.npy',allow_pickle=False)[:,None]>>np.arange(N*N,dtype=np.uint32))&1).astype(np.int32).reshape(-1,N,N);mats=gold.copy();rows=[];B=len(mats)
 for mode in ('inf','mix'):
  w,meta=base.read_checkpoint(R/f'trained_models/Card_5/identity-{mode}/alphacnot_5ALL_id.pkl',5);cfg=meta['config'];p=jax.tree.map(jnp.asarray,w);actual=np.asarray(net(p['pi'],jnp.asarray(gold)));expected=base.forward(w['pi'],gold.astype(np.float32).reshape(len(gold),-1));assert np.allclose(actual,expected,atol=4e-5,rtol=4e-5),(actual-expected).max();inf=mode=='inf'
  def recurrent(params,key,acts,env):
   mat,ops=env;mat=action(mat,acts);ops=ops+1;d=(mat!=I).sum((1,2)).astype(jnp.float32);goal=d==0;done=goal|(ops>=100);r=jnp.where(goal,1.,-d/N if inf else -1.);v=net(params['V'],mat)[:,0];v=jnp.where(done,0.,v);prior=net(params['pi'],mat);return mctx.RecurrentFnOutput(reward=r,discount=(~done)*cfg['discount'],prior_logits=prior,value=v),(mat,ops)
  for sims in (50,):
   @jax.jit
   def search(params,key,mat,ops):
    prior=net(params['pi'],mat);v=net(params['V'],mat)[:,0];root=mctx.RootFnOutput(prior_logits=prior,value=v,embedding=(mat,ops));o=mctx.gumbel_muzero_policy(params=params,rng_key=key,root=root,recurrent_fn=recurrent,num_simulations=sims,max_depth=cfg['max_depth'],max_num_considered_actions=G,gumbel_scale=cfg['gumbel_scale'],qtransform=functools.partial(mctx.qtransform_completed_by_mix_value,use_mixed_value=cfg['use_mixed_value'],value_scale=cfg['value_scale'],maxvisit_init=cfg['maxvisit_init'],rescale_values=cfg['q_rescale'],epsilon=cfg['q_epsilon']));return o.action
   mat=mats.copy();seq=[[] for _ in range(B)];raw=[[] for _ in range(B)];done=np.zeros(B,bool);key=jax.random.PRNGKey(29413)
   for t in range(100):
    key,sub=jax.random.split(key);acts=np.asarray(search(p,sub,jnp.asarray(mat),jnp.full(B,t,dtype=jnp.int32)))
    for i,a in enumerate(acts):
     if done[i]:continue
     raw[i].append(mat[i].tolist());seq[i].append(int(a));u,v=ACT[a];mat[i,v]^=mat[i,u];done[i]=bool((mat[i]==np.eye(N,dtype=np.int32)).all())
    if done.all():break
   for i in range(B):assert verify(mats[i],seq[i])==done[i];rows.append(dict(mode=mode,sims=sims,gold=i,rep=0,steps=len(seq[i]),solved=bool(done[i]),actions=seq[i],states=raw[i]))
   print(mode,sims,'all solved',done.sum(),'mean steps',float(np.mean([len(s) for s in seq])),flush=True)
 (P/'fresh_mcts.json').write_text(json.dumps(dict(jax=jax.__version__,mctx=mctx.__version__,numpy=np.__version__,backend=jax.default_backend(),rng_key=29413,wall=time.time()-t0,rows=rows),indent=2))
if __name__=='__main__':main()
