import os
os.environ['JAX_PLATFORMS']='cpu';os.environ['OMP_NUM_THREADS']='1';os.environ['OPENBLAS_NUM_THREADS']='1'
import sys,itertools,json,gzip,time,functools
from pathlib import Path
import jax,jax.numpy as jnp,mctx,numpy as np
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'symmetry'));import run as b
N=b.N;G=b.G;ACT=np.array(b.ACT,np.int32);A=jnp.array(ACT);I=jnp.eye(N,dtype=jnp.int32)
def net(w,obs):
 x=obs.astype(jnp.float32).reshape(len(obs),N*N)
 def linear(x,k):q=w['linear' if k==0 else 'linear_'+str(k)];return x@q['w']+q['b']
 for k in (0,3,6):s=linear(x,k);x=jax.nn.elu(s);x=jax.nn.elu(linear(x,k+1));x=jax.nn.elu(linear(x,k+2)+s)
 return linear(x,9)
def action(mat,acts,hybrid):
 idx=jnp.arange(len(mat));i,j=A[acts%G].T;row=mat.at[idx,j].set((mat[idx,j]+mat[idx,i])%2)
 if not hybrid:return row
 col=mat.at[idx,:,j].set((mat[idx,:,j]+mat[idx,:,i])%2);return jnp.where((acts>=G)[:,None,None],col,row)
def main():
 t0=time.time();raw=json.load(gzip.open(P/'raw.json.gz','rt'));roots=raw['gold']+[x['state'] for x in raw['fresh']];mats=b.mat(roots).reshape(-1,N,N).astype(np.int32);B=len(mats);w,meta=b.b.read_checkpoint(b.b.R/'trained_models/Card_5/identity-mix/alphacnot_5ALL_id.pkl',5);cfg=meta['config'];p=jax.tree.map(jnp.asarray,w);out={};assert np.allclose(np.asarray(net(p['pi'],jnp.asarray(mats[:100]))),b.forward(w['pi'],roots[:100]),atol=4e-5,rtol=4e-5)
 for name,sims,hybrid,col in [('row50',50,False,False),('col50',50,False,True),('row100',100,False,False),('hybrid50',50,True,False)]:
  def pred(params,mat):
   pi=net(params['pi'],mat);v=net(params['V'],mat)[:,0]
   if hybrid:
    tp=jnp.swapaxes(mat,1,2);pi=jnp.concatenate((jax.nn.log_softmax(pi),jax.nn.log_softmax(net(params['pi'],tp))),axis=1);v=(v+net(params['V'],tp)[:,0])/2
   return pi,v
  def recurrent(params,key,acts,env):
   mat,ops=env;mat=action(mat,acts,hybrid);ops+=1;goal=(mat==I).all((1,2));done=goal|(ops>=100);r=jnp.where(goal,1.,-1.);pi,v=pred(params,mat);v=jnp.where(done,0.,v);return mctx.RecurrentFnOutput(reward=r,discount=(~done)*cfg['discount'],prior_logits=pi,value=v),(mat,ops)
  @jax.jit
  def search(params,key,mat,ops):
   pi,v=pred(params,mat);root=mctx.RootFnOutput(prior_logits=pi,value=v,embedding=(mat,ops));o=mctx.gumbel_muzero_policy(params=params,rng_key=key,root=root,recurrent_fn=recurrent,num_simulations=sims,max_depth=cfg['max_depth'],max_num_considered_actions=G*(2 if hybrid else 1),gumbel_scale=cfg['gumbel_scale'],qtransform=functools.partial(mctx.qtransform_completed_by_mix_value,use_mixed_value=cfg['use_mixed_value'],value_scale=cfg['value_scale'],maxvisit_init=cfg['maxvisit_init'],rescale_values=cfg['q_rescale'],epsilon=cfg['q_epsilon']));return o.action
  mat=mats.transpose(0,2,1).copy() if col else mats.copy();seq=[[] for _ in range(B)];left=[[] for _ in range(B)];right=[[] for _ in range(B)];states=[[] for _ in range(B)];done=np.zeros(B,bool);key=jax.random.PRNGKey(20261203);active_sum=0
  for t in range(100):
   key,sub=jax.random.split(key);aa=np.asarray(search(p,sub,jnp.asarray(mat),jnp.full(B,t,dtype=jnp.int32)));active_sum+=int((~done).sum())
   for i,a0 in enumerate(aa):
    if done[i]:continue
    a=int(a0);states[i].append(b.pack(mat[i]));seq[i].append(a);u,v=ACT[a%G]
    if a>=G:
     mat[i,:,v]^=mat[i,:,u];right[i].append(b.AI[(int(v),int(u))])
    else:mat[i,v]^=mat[i,u];left[i].append(a)
    done[i]=bool((mat[i]==np.eye(N,dtype=np.int32)).all())
   if done.all():break
  rows=[];lens=[];dd=b.D[roots].astype(int)
  for i in range(B):
   actual=left[i]+right[i][::-1]
   if col:actual=[b.AI[(b.ACT[a][1],b.ACT[a][0])] for a in actual[::-1]]
   assert b.verify(roots[i],actual)==bool(done[i]);cost=len(actual) if done[i] else 100;lens.append(cost);rows.append(dict(index=i,state=b.state(roots[i]),distance=int(dd[i]),solved=bool(done[i]),length=cost,steps=seq[i],assembled=actual,states=states[i]))
  lens=np.array(lens);stats=dict(gold_opt=int((lens[:100]==dd[:100]).sum()),fresh_opt=int((lens[100:]==dd[100:]).sum()),gold_gap=float((lens[:100]-dd[:100]).mean()),fresh_gap=float((lens[100:]-dd[100:]).mean()),active_nominal_head_pairs=active_sum*(sims+1)*(2 if hybrid else 1),padded_nominal_head_pairs=(t+1)*B*(sims+1)*(2 if hybrid else 1),all_solved=int(done.sum()));out[name]=dict(stats=stats,rows=rows);print(name,stats,flush=True)
 r=np.minimum([x['length'] for x in out['row50']['rows']],[x['length'] for x in out['col50']['rows']]);dd=b.D[roots].astype(int);portfolio=dict(gold_opt=int((r[:100]==dd[:100]).sum()),fresh_opt=int((r[100:]==dd[100:]).sum()),gold_gap=float((r[:100]-dd[:100]).mean()),fresh_gap=float((r[100:]-dd[100:]).mean()),active_nominal_head_pairs=out['row50']['stats']['active_nominal_head_pairs']+out['col50']['stats']['active_nominal_head_pairs']);print('portfolio',portfolio,flush=True)
 (P/'mcts_summary.json').write_text(json.dumps(dict(wall_seconds=time.time()-t0,models={k:v['stats'] for k,v in out.items()},portfolio=portfolio,meta=meta,jax=jax.__version__,mctx=mctx.__version__),indent=2))
 with gzip.GzipFile(P/'mcts_raw.json.gz','wb',mtime=0) as f:f.write(json.dumps(out,separators=(',',':')).encode())
if __name__=='__main__':main()
