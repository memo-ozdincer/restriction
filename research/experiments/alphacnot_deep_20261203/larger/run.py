import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['VECLIB_MAXIMUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1';os.environ['JAX_PLATFORMS']='cpu'
import sys,itertools,json,time,gzip,functools,hashlib,argparse
from pathlib import Path
import numpy as np,jax,jax.numpy as jnp,mctx
P=Path(__file__).resolve().parent;S=P.parent.parent/'standard_discovery_20261203/circuits';sys.path.insert(0,str(S));import alpha_access as base

def inv(x):
 r=x.copy();n=len(r);t=np.eye(n,dtype=np.uint8)
 for c in range(n):
  k=c+np.flatnonzero(r[c:,c])[0];r[[c,k]]=r[[k,c]];t[[c,k]]=t[[k,c]]
  for j in range(n):
   if j!=c and r[j,c]:r[j]^=r[c];t[j]^=t[c]
 assert np.array_equal(r,np.eye(n,dtype=np.uint8));return t

def trans(x,kind):return x if kind==0 else inv(x) if kind==1 else x.T if kind==2 else inv(x).T

def orient(x,k,p):
 z=trans(x,k);q=np.argsort(p);return z[np.ix_(q,q)]
def back(seq,k,p,A,AI):
 q=np.argsort(p);a=[(int(q[A[x][0]]),int(q[A[x][1]])) for x in seq]
 if k in (1,2):a=a[::-1]
 if k in (2,3):a=[(j,i) for i,j in a]
 return [AI[z] for z in a]

def verify(x,seq,A):
 n=len(x);xs=((np.arange(1<<n)[:,None]>>np.arange(n))&1).astype(np.uint8);ys=(xs@x.T)&1
 for a in seq:i,j=A[a];ys[:,j]^=ys[:,i]
 return np.array_equal(xs,ys)
def key(x):return np.packbits(x.reshape(len(x),-1),axis=1,bitorder='little').tobytes()  # unused

def greedy(w,mats,A):
 cur=mats.copy();B=len(cur);n=cur.shape[1];seq=[[] for _ in cur];seen=[set() for _ in cur];status=['active']*B;memo={};logical=0;unique=0;I=np.eye(n,dtype=np.uint8)
 for tick in range(100):
  ids=[];keys=[]
  for i,x in enumerate(cur):
   if status[i]!='active':continue
   if np.array_equal(x,I):status[i]='solved';continue
   k=np.packbits(x.ravel(),bitorder='little').tobytes()
   if k in seen[i]:status[i]='cycle';continue
   seen[i].add(k);ids.append(i);keys.append(k)
  if not ids:break
  missing={k:cur[i] for i,k in zip(ids,keys) if k not in memo};ms=list(missing);logical+=len(ids);unique+=len(ms)
  for t in range(0,len(ms),1024):
   take=ms[t:t+1024];x=np.array([missing[k] for k in take]);logit=base.forward(w,x.reshape(len(x),-1).astype('f'));memo.update(zip(take,logit.argmax(1).tolist()))
  for i,k in zip(ids,keys):a=memo[k];u,v=A[a];cur[i,v]^=cur[i,u];seq[i].append(int(a))
 for i,x in enumerate(cur):
  if status[i]=='active':status[i]='solved' if np.array_equal(x,I) else 'timeout'
 return seq,status,logical,unique

def net(w,obs,n):
 x=obs.astype(jnp.float32).reshape(len(obs),n*n)
 def linear(x,k):q=w['linear' if k==0 else 'linear_'+str(k)];return x@q['w']+q['b']
 for k in (0,3,6):s=linear(x,k);x=jax.nn.elu(s);x=jax.nn.elu(linear(x,k+1));x=jax.nn.elu(linear(x,k+2)+s)
 return linear(x,9)
def mcts_run(w,cfg,mats,A,mode):
 n=mats.shape[1];G=len(A);aj=jnp.array(A,np.int32);I=jnp.eye(n,dtype=jnp.int32);B=len(mats);p=jax.tree.map(jnp.asarray,w);inf=mode=='inf'
 assert np.allclose(np.asarray(net(p['pi'],jnp.asarray(mats),n)),base.forward(w['pi'],mats.reshape(B,-1).astype('f')),atol=1e-4,rtol=1e-4)
 def recurrent(params,key,acts,env):
  mat,ops=env;idx=jnp.arange(len(mat));i,j=aj[acts].T;mat=mat.at[idx,j].set((mat[idx,j]+mat[idx,i])%2);ops+=1;d=(mat!=I).sum((1,2)).astype(jnp.float32);goal=d==0;done=goal|(ops>=100);r=jnp.where(goal,1.,-d/n if inf else -1.);v=net(params['V'],mat,n)[:,0];v=jnp.where(done,0.,v);pi=net(params['pi'],mat,n);return mctx.RecurrentFnOutput(reward=r,discount=(~done)*cfg['discount'],prior_logits=pi,value=v),(mat,ops)
 @jax.jit
 def search(params,key,mat,ops):
  pi=net(params['pi'],mat,n);v=net(params['V'],mat,n)[:,0];root=mctx.RootFnOutput(prior_logits=pi,value=v,embedding=(mat,ops));o=mctx.gumbel_muzero_policy(params=params,rng_key=key,root=root,recurrent_fn=recurrent,num_simulations=50,max_depth=cfg['max_depth'],max_num_considered_actions=G,gumbel_scale=cfg['gumbel_scale'],qtransform=functools.partial(mctx.qtransform_completed_by_mix_value,use_mixed_value=cfg['use_mixed_value'],value_scale=cfg['value_scale'],maxvisit_init=cfg['maxvisit_init'],rescale_values=cfg['q_rescale'],epsilon=cfg['q_epsilon']));return o.action
 cur=mats.astype(np.int32).copy();seq=[[] for _ in cur];done=np.zeros(B,bool);key=jax.random.PRNGKey(20261203);logical=0
 for t in range(100):
  key,ss=jax.random.split(key);a=np.asarray(search(p,ss,jnp.asarray(cur),jnp.full(B,t,dtype=jnp.int32)));logical+=int((~done).sum())*51
  for i,aa in enumerate(a):
   if done[i]:continue
   u,v=A[aa];cur[i,v]^=cur[i,u];seq[i].append(int(aa));done[i]=bool((cur[i]==np.eye(n,dtype=np.int32)).all())
  if done.all():break
 return seq,done,logical,(t+1)*B*51

def main():
 t0=time.time();args=argparse.ArgumentParser();args.add_argument('--width',type=int,required=True);n=args.parse_args().width;A=list(itertools.permutations(range(n),2));AI={a:i for i,a in enumerate(A)};gold=np.stack([np.load(base.R/f'Gold Matrices/Card_{n}/matrix_{i:03}.npy',allow_pickle=False).astype(np.uint8) for i in range(100)]);rng=np.random.default_rng(20261203+n);coords=[(0,tuple(range(n)))];seen=set(coords)
 while len(coords)<51:
  v=(int(rng.integers(4)),tuple(rng.permutation(n).tolist()))
  if v not in seen:coords.append(v);seen.add(v)
 mats=np.stack([orient(x,k,p) for x in gold for k,p in coords]);out={};summ={}
 for mode in ('mix','inf'):
  w,meta=base.read_checkpoint(base.R/f'trained_models/Card_{n}/identity-{mode}/alphacnot_{n}ALL_id.pkl',n);seq,status,logical,unique=greedy(w['pi'],mats,A);gs=[]
  for i,x in enumerate(gold):
   ls=[]
   for j,(k,p) in enumerate(coords):
    ix=i*len(coords)+j;z=back(seq[ix],k,p,A,AI);ok=status[ix]=='solved'
    if ok:assert verify(x,z,A)
    ls.append(dict(length=len(z) if ok else 100,status=status[ix],sequence=z))
   gs.append(ls)
  lens=np.array([[x['length'] for x in r] for r in gs]);ms,done,ml,mp=mcts_run(w,meta['config'],gold,A,mode);mlens=np.array([len(z) if ok else 100 for z,ok in zip(ms,done)]);assert all(verify(x,z,A)==bool(ok) for x,z,ok in zip(gold,ms,done));out[mode]=dict(meta=meta,greedy=gs,mcts=[dict(length=int(l),solved=bool(ok),sequence=z) for l,ok,z in zip(mlens,done,ms)]);summary=dict(original_mean=float(lens[:,0].mean()),mcts_mean=float(mlens.mean()),mcts_solved=int(done.sum()),greedy_all_logical=logical,greedy_unique=unique,mcts_active_nominal_head_pairs=ml,mcts_padded_nominal_head_pairs=mp,portfolio={})
  for K in (1,4,16,50):
   m=lens[:,1:K+1].min(1);summary['portfolio'][str(K)]=dict(mean=float(m.mean()),solved=int((m<100).sum()),better=int((m<mlens).sum()),equal=int((m==mlens).sum()),worse=int((m>mlens).sum()),logical_policy=sum(len(x['sequence']) for ls in gs for x in ls[1:K+1]))
  summ[mode]=summary;print(n,mode,summary,flush=True)
 (P/f'{n}-summary.json').write_text(json.dumps(dict(width=n,wall_seconds=time.time()-t0,coords=[(k,list(p)) for k,p in coords],models=summ,jax=jax.__version__,mctx=mctx.__version__,source_sha256={str(i):hashlib.sha256((base.R/f'Gold Matrices/Card_{n}/matrix_{i:03}.npy').read_bytes()).hexdigest() for i in range(100)}),indent=2))
 with gzip.GzipFile(P/f'{n}-raw.json.gz','wb',mtime=0) as f:f.write(json.dumps(dict(gold=gold.tolist(),coords=[(k,list(p)) for k,p in coords],models=out),separators=(',',':')).encode())
if __name__=='__main__':main()
