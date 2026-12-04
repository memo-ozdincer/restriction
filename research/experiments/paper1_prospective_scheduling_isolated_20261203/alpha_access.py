"""Independent exact frozen policy-prior audit of public AlphaCNOT. No external code imports."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['VECLIB_MAXIMUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import pickle,pickletools,collections,itertools,json,hashlib,time,sys
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;R=Path('/tmp/alpha-cnot-research');N=4;ACT=list(itertools.permutations(range(N),2));G=len(ACT);I=(1,2,4,8)
class Safe(pickle.Unpickler):
    allowed={('numpy._core.multiarray','_reconstruct'):np._core.multiarray._reconstruct,('numpy.core.multiarray','_reconstruct'):np._core.multiarray._reconstruct,('numpy','ndarray'):np.ndarray,('numpy','dtype'):np.dtype,('optax._src.transform','ScaleByAdamState'):collections.namedtuple('ScaleByAdamState','count mu nu'),('optax._src.base','EmptyState'):collections.namedtuple('EmptyState','')}
    def find_class(self,m,n):
        if (m,n) not in self.allowed:raise ValueError(('unapproved checkpoint global',m,n))
        return self.allowed[m,n]

def read_checkpoint(file,n=4):
    # No generic upstream loader. GLOBAL names are independently reviewed; strict allowlist above.
    b=file.read_bytes();assert len(b)<32_000_000
    d=Safe(open(file,'rb')).load();cfg=d['config'];assert cfg['n']==n and cfg['topology']=='all' and cfg['activation']=='elu' and cfg['architecture']=='residual' and cfg['observation']=='matrix' and cfg['layers']==9 and cfg['terminal_mode']=='identity-only'
    for name,v in d['state']['params'].items():
      assert name in ['V','pi'];assert len(v)==10
      for x in v.values():assert set(x)=={'w','b'} and all(type(z) is np.ndarray and z.dtype==np.float32 and np.isfinite(z).all() for z in x.values())
    return d['state']['params'],dict(sha=hashlib.sha256(b).hexdigest(),config=cfg,update=int(d['state']['update']),protocol=d['training_protocol'])

def move(s,a):
 i,j=ACT[a];return tuple(v^s[i] if k==j else v for k,v in enumerate(s))
def graph():
 d={I:0};states=[I];dist=[0];p=0
 while p<len(states):
  for a in range(G):
   z=move(states[p],a)
   if z not in d:d[z]=len(states);states.append(z);dist.append(dist[p]+1)
  p+=1
 assert len(states)==20160
 T=np.array([[d[move(s,a)] for a in range(G)] for s in states],np.int32);return states,np.array(dist),T,d

def inputmat(states):return ((np.array(states,dtype=np.uint8)[:,:,None]>>np.arange(N))&1).astype(np.float32).reshape(len(states),N*N)
def elu(x):
 y=x.copy();m=y<0;y[m]=np.expm1(y[m]);return y

def forward(w,x):
 def linear(x,k):
  q=w['linear' if k==0 else 'linear_'+str(k)];return x@q['w']+q['b']
 for j in (0,3,6):
  s=linear(x,j);x=elu(s);x=elu(linear(x,j+1));x=elu(linear(x,j+2)+s)
 return linear(x,9)

def exact_dp(p,T,d):
 n=len(T);v=np.zeros((n,4),float);v[0]=1;pre=v.copy();greedycost=np.full(n,10);greedycost[0]=0;greedy=p.argmax(1);force=np.zeros((n,4),bool);act=np.zeros((n,4),int);good=d[T]==d[:,None]-1
 for dd in range(1,int(d.max())+1):
  ids=np.flatnonzero(d==dd);z=T[ids];g=good[ids];q=p[ids]
  for k in range(4):
   v[ids,k]=(q*v[z,k]*g).sum(1)
   if k:
    f=np.where(g,v[z,k-1],-1);a=f.argmax(1);u=f[np.arange(len(a)),a];m=u>v[ids,k];v[ids,k]=np.maximum(v[ids,k],u);act[ids,k]=a;force[ids,k]=m
   pre[ids,k]=np.where(g,pre[z,k-1],0).max(1) if k else v[ids,0]
  cost=np.where(g,greedycost[z]+(np.arange(G)!=greedy[ids,None]),99);greedycost[ids]=cost.min(1)
 return v,pre,greedycost,force,act,good

def trace(s,policy,T):
 out=[];seen={};
 for k in range(64):
  if s==0:return out,'solved'
  if s in seen:return out,'cycle'
  seen[s]=k;a=int(policy[s]);out.append((s,a));s=T[s,a]
 return out,'timeout'
def verify(s0,seq,states,T,expect=True):
 # Independent scalar simulation, apply reduction to every input from initial matrix.
 rows=states[s0];truth=[sum(((r&x).bit_count()%2)<<i for i,r in enumerate(rows)) for x in range(1<<N)];s=s0
 for a in seq:
  i,j=ACT[a];truth=[x^(((x>>i)&1)<<j) for x in truth];s=T[s,a]
 goal=truth==list(range(1<<N));assert goal==(s==0)
 if expect:assert goal

def rows_summary(mask,p,vs,pr,gcost,dist,greedy,vg):
 return dict(n=int(mask.sum()),optimal_policy_prob_mean=float(vs[mask,0].mean()),optimal_prob_median=float(np.median(vs[mask,0])),forced_mean=vs[mask].mean(0).tolist(),prefix_mean=pr[mask].mean(0).tolist(),forced_at_least90=[int((vs[mask,k]>=.9).sum()) for k in range(4)],native_greedy_solved=int((greedy[mask]>=0).sum()),native_greedy_optimal=int((greedy[mask]==dist[mask]).sum()),value_greedy_solved=int((vg[mask]>=0).sum()),value_greedy_optimal=int((vg[mask]==dist[mask]).sum()),min_greedy_overrides=collections.Counter(map(int,gcost[mask])))
def main():
 t0=time.time();states,dist,T,d=graph();X=inputmat(states);gold_files=sorted((R/'Gold Matrices/Card_4').glob('*.npy'));assert len(gold_files)==100;gold=[];gh={}
 for f in gold_files:
  x=np.load(f,allow_pickle=False);assert x.shape==(N,N) and np.all((x==0)|(x==1));s=tuple(int(sum(int(x[i,j])<<j for j in range(N))) for i in range(N));gold.append(d[s]);gh[f.name]=hashlib.sha256(f.read_bytes()).hexdigest()
 assert len(set(gold))==100;goldmask=np.zeros(len(T),bool);goldmask[gold]=1;out={};
 for mode in ('mix','inf'):
  file=R/f'trained_models/Card_4/identity-{mode}/alphacnot_4ALL_id.pkl';weights,meta=read_checkpoint(file);logits=np.concatenate([forward(weights['pi'],x) for x in np.array_split(X,40)]);V=np.concatenate([forward(weights['V'],x)[:,0] for x in np.array_split(X,40)]);assert np.allclose(forward(weights['pi'],X[gold[:10]]),logits[gold[:10]],atol=2e-4,rtol=2e-4)
  z=logits.astype(np.float64);p=np.exp(z-z.max(1,keepdims=True));p/=p.sum(1,keepdims=True);vs,pr,gcost,force,act,good=exact_dp(p,T,dist);pi=p.argmax(1);vg=V[T].argmax(1);greedy=np.full(len(T),-1);valu=np.full(len(T),-1)
  for i in range(len(T)):
   for policy,outcome in ((pi,greedy),(vg,valu)):
    seq,why=trace(i,policy,T)
    if why=='solved':outcome[i]=len(seq);verify(i,[a for _,a in seq],states,T)
  full=np.ones(len(T),bool);full[0]=0
  cases=[]; gold_order=sorted(gold,key=lambda s:vs[s,2]-vs[s,0],reverse=True)
  for s0 in gold_order[:10]:
   r=dict(gold=gold.index(s0),state=list(states[s0]),distance=int(dist[s0]),native=vs[s0].tolist(),prefix=pr[s0].tolist(),greedy_overrides=int(gcost[s0]),raw_greedy=[])
   seq,why=trace(s0,pi,T);r['greedy_status']=why;r['raw_greedy']=[dict(state=list(states[s]),action=list(ACT[a]),p=float(p[s,a]),distance=int(dist[s]),nextdistance=int(dist[T[s,a]])) for s,a in seq]
   s=s0;k=2;seq=[];r['adaptive2']=[]
   while s:
    if k and force[s,k]:a=int(act[s,k]);k-=1;forced=True
    else:a=int(np.argmax(np.where(good[s],p[s]*vs[T[s],k],-1)));forced=False
    r['adaptive2'].append(dict(state=list(states[s]),action=list(ACT[a]),p=float(p[s,a]),forced=forced,distance=int(dist[s]),value=float(V[s])));seq.append(a);s=T[s,a];assert len(seq)<=dist[s0]
   verify(s0,seq,states,T);cases.append(r)
  rows=[dict(gold=i,state=list(states[s]),distance=int(dist[s]),p=vs[s].tolist(),prefix=pr[s].tolist(),native_greedy=int(greedy[s]),value_greedy=int(valu[s]),overrides=int(gcost[s])) for i,s in enumerate(gold)];out[mode]=dict(meta=meta,full=rows_summary(full,p,vs,pr,gcost,dist,greedy,valu),gold=rows_summary(goldmask,p,vs,pr,gcost,dist,greedy,valu),cases=cases,gold_rows=rows);print(mode,out[mode]['gold'],flush=True)
  np.savez_compressed(P/f'alpha_{mode}_all.npz',states=np.array(states,np.uint8),dist=dist,logits=logits,V=V,p=vs,prefix=pr,greedy=greedy,value_greedy=valu,overrides=gcost)
 (P/'alpha_access.json').write_text(json.dumps(dict(revision='d7107c5b3aee45b0d807260dca3f27dcb3b9a6a3',gold_sha=gh,models=out,wall=time.time()-t0),indent=2))
if __name__=='__main__':main()
