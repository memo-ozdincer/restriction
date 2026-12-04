"""Selected TAC pre13 mechanism audit; frozen data; exact shortest-path DP gradients."""
import os,sys,json,hashlib,time,math,argparse
from pathlib import Path
import numpy as np
from contextlib import nullcontext
a=argparse.ArgumentParser();a.add_argument('--prior',type=Path,required=True);a.add_argument('--cross',type=Path,required=True);a.add_argument('--out',type=Path,required=True);args=a.parse_args();prior=args.prior.resolve();cross=args.cross.resolve();out=args.out;out.mkdir(exist_ok=False)
sys.path.insert(0,str(prior/'source'))
import base_train as bt
import evaluate as ev
bt.LR=4e-5*3
data=np.load(prior/'source/train.npz');X=data['states'];bank=np.load(prior/'results/bank.npz')
kr=bank['kl_rows'];rr=bank['replay_rows'];panel=bank['competence_panel'];rare=ev.E['test'];gold=ev.E['gold'];n=len(X)
ref=dict(np.load(prior/'source/failure/initial.npz'));keys=list(ref);shapes={k:ref[k].shape for k in keys};lens=[ref[k].size for k in keys];splits=np.cumsum(lens)[:-1]
def cp(x):return {k:v.copy() for k,v in x.items()}
def zeros(x):return {k:np.zeros_like(v) for k,v in x.items()}
def flat(x):return np.concatenate([x[k].ravel() for k in keys]).astype('d')
def unflat(x):return {k:y.reshape(shapes[k]) for k,y in zip(keys,np.split(x,splits))}
def norm(x):return np.linalg.norm(flat(x)) if isinstance(x,dict) else np.linalg.norm(x)
def delta(x,y):return {k:v.astype('d')-y[k] for k,v in x.items()}
def grad(w,i,mode):
 u=bank[f'rows_{i}'];counts=bank[f'counts_{i}'];rows=np.union1d(np.union1d(u,kr),rr)
 pp=bt.prob(bt.logits(w,X[rows])).astype('f');ix=np.searchsorted(rows,u);cc=np.zeros_like(pp)
 cc[ix]={'pos':counts[0],'signed':counts[1],'neg':counts[1]-counts[0]}[mode]
 return bt.backward(w,X[rows],pp*cc.sum(1,keepdims=True)-cc)
def h(w):
 z=hashlib.sha256()
 for k,x in sorted(w.items()):z.update(k.encode());z.update(x.tobytes())
 return z.hexdigest()
w0=cp(ref);m0=zeros(w0);v0=zeros(w0);mp=zeros(w0);mn=zeros(w0);decomp=[]
for i in range(12):
 gp=grad(w0,i,'pos');gn=grad(w0,i,'neg');gs=grad(w0,i,'signed')
 for k in w0:
  mp[k]*=.9;mp[k]+=.1*gp[k];mn[k]*=.9;mn[k]+=.1*gn[k]
 bt.adam(w0,gs,m0,v0,i+1)
 decomp.append(dict(step=i+1,pos_grad=norm(gp),neg_grad=norm(gn),signed_grad=norm(gs),pos_m=norm(mp),neg_m=norm(mn),signed_m=norm(m0),m_error=norm({k:mp[k]+mn[k]-m0[k] for k in w0})))
priorproof=json.load(open(cross/'results/replay.json'))['signed']
assert [h(x) for x in (w0,m0,v0)]==[priorproof[k] for k in ('pre_hash','pre_m_hash','pre_v_hash')]
print('AUTH',decomp[-1],flush=True)
wflat=flat(w0);NORM=norm(wflat)
def metric(w):
 p=bt.prob(bt.logits(w,X));q=np.zeros(n);q[ev.goal]=1
 for d in range(1,int(ev.dist.max())+1):
  r=np.flatnonzero(ev.dist==d);z=ev.T[r];q[r]=(p[r]*q[z]*(ev.dist[z]==d-1)).sum(1)
 cur=np.arange(n);solved=cur==ev.goal;length=np.zeros(n,np.int32)
 for t in range(1,10):
  act=p[cur].argmax(1);cur=ev.T[cur,act];first=(cur==ev.goal)&~solved;length[first]=t;solved|=cur==ev.goal
 return q,solved&(length==ev.dist),p
q0,e0,p0=metric(w0)
archive=np.load(prior/'source/failure/raw.npz')
excluded=np.unique(np.concatenate((data['train'],data['easy'],panel,rare,gold,archive['roots'].ravel(),*[bank[f'rows_{i}'] for i in range(160)])))
pool=np.setdiff1d(np.arange(n),excluded);rng=np.random.default_rng(9431)
heldout=np.sort(rng.choice(pool,min(len(pool),512),replace=False));assert len(heldout)>0
print('nontraining/unvisited bank subset',len(heldout),'of',len(pool),flush=True)
raw={};records=[];pending=[]
def wfrom(d):return {k:x.astype(w0[k].dtype) for k,x in unflat(wflat+d).items()}
def report(name,d,extra=None):
 pending.append((name,d.copy(),extra))
def evaluate_condition(name,d,extra=None):
 w=wfrom(d);q,e,_=metric(w);raw[name+'_q']=q;raw[name+'_greedy']=e
 r=dict(name=name,norm=norm(delta(w,w0)),extra=extra)
 for label,ix in [('rare',rare),('broad',np.arange(n)),('training',panel),('nontraining',heldout)]:
  r[label+'_q']=float(q[ix].mean());r[label+'_greedy']=int(e[ix].sum());r[label+'_n']=len(ix)
  r[label+'_q90_gain']=int(((q0[ix]<.9)&(q[ix]>=.9)).sum());r[label+'_q90_lost']=int(((q0[ix]>=.9)&(q[ix]<.9)).sum())
  r[label+'_greedy_gain']=int((~e0[ix]&e[ix]).sum());r[label+'_greedy_lost']=int((e0[ix]&~e[ix]).sum())
 records.append(r);print(name,r['rare_q'],r['broad_q'],r['training_q'],r['norm'],flush=True)
 return r
def coast(mode,kind):
 w=cp(w0);m=cp(m0);v=cp(v0)
 if kind=='clear':m=zeros(m)
 elif kind=='fresh':m=zeros(m);v=zeros(v)
 elif kind=='mpos':m=cp(mp)
 elif kind=='mneg':m=cp(mn)
 gg=zeros(w) if mode=='zero' else grad(w0,12,mode)
 ds={}
 for j in range(1,12):
  bt.adam(w,gg if j==1 else zeros(w),m,v,12+j)
  if j in (1,11):ds[j]=flat(delta(w,w0))
 return ds
def matched(x,target):
 t=norm(x);return x*(target/t) if t>0 else x.copy()
report('frozen',np.zeros_like(wflat))
dir={}
for mode in ('zero',):
 for kind in ('native','mpos'):
  ds=coast(mode,kind)
  for j,d in ds.items():
   dir[mode,kind,j]=d;report(f'{mode}_{kind}_{j}',d)
   if kind=='clear' and mode!='zero':
    target=norm(dir[mode,'native',j]);report(f'{mode}_clear_matched_{j}',matched(d,target))
# Basis: no heldout roots in shortest-path closure.
forbidden=set(np.flatnonzero(ev.forbid).tolist())|set(rare.tolist())|set(gold.tolist())
def closure(root):
 s={int(root)};front=list(s)
 for x in front:
  for y in ev.T[x]:
   if ev.dist[y]==ev.dist[x]-1 and int(y) not in s:s.add(int(y));front.append(int(y))
 return np.array(sorted(s))
eligible=[]
for r in sorted(panel.tolist()):
 if q0[r]>=.9:
  c=closure(r)
  if not any(int(x) in forbidden for x in c):eligible.append((r,c))
eligible=eligible[:128]
assert eligible, 'no eligible mastered training roots'
# d q(root) / d logits at reachable states; exact DP derivative of true native shortest-hit q.
def qgrad(root,c):
 adj=np.zeros(n);adj[root]=1.
 for dh in range(int(ev.dist[root]),0,-1):
  rows=c[ev.dist[c]==dh];t=ev.T[rows];good=ev.dist[t]==dh-1
  np.add.at(adj,t[good],(adj[rows,None]*p0[rows])[good])
 rows=c[c!=ev.goal];t=ev.T[rows];good=ev.dist[t]==ev.dist[rows,None]-1
 vals=q0[t]*good;g=(adj[rows,None]*p0[rows]*(vals-q0[rows,None])).astype('f')
 return flat(bt.backward(w0,X[rows],g))
G0=qgrad(*eligible[0]);r0=eligible[0][0];u=G0/norm(G0);eps=.0005
qp=metric(wfrom(eps*u))[0][r0];qm=metric(wfrom(-eps*u))[0][r0];fd=(qp-qm)/(2*eps);assert abs(fd-norm(G0))<=max(.02*norm(G0),1e-4),(fd,norm(G0))
G=np.empty((len(eligible),len(wflat)),dtype='f');gn=[]
for i,(r,c) in enumerate(eligible):
 g=qgrad(r,c);gn.append(float(norm(g)));G[i]=g/max(norm(g),1e-30)
 # retain all gradients equally normalized, no selection on test
with nullcontext():
 gram=G@G.T
 eig,U=np.linalg.eigh(gram.astype('d'));order=np.argsort(eig)[::-1];eig=eig[order];U=U[:,order];rank=int((eig>1e-8).sum())
 ks=[k for k in (1,4,16,32,64,128) if k<=rank]
 if not ks:raise RuntimeError('zero basis rank')
 # orthonormal basis via Gram eigenvectors, and QR refinement for numerical stability.
 Q=(G.T@U[:,:max(ks)].astype('f') / np.sqrt(eig[:max(ks)]).astype('f')).astype('d')
 Q,_=np.linalg.qr(Q,mode='reduced')
 del gram
 print('basis',len(eligible),rank,ks,float(np.max(np.abs(Q.T@Q-np.eye(Q.shape[1])))),flush=True)
 d=dir['zero','mpos',11];coeff=Q.T@d
 projs={k:Q[:,:k]@coeff[:k] for k in ks}
 # Save train only gradient effects; report linearity at small and large scales.
 predicted0=(G@d.astype('f')).tolist()
 meta=dict(eligible_ids=[r for r,c in eligible],gradient_norm=gn,eigenvalues=eig.tolist(),rank=rank,ks=ks,fd=float(fd),fd_true=float(norm(G0)),original_normalized_gradient_response=predicted0)
# Authenticate training basis independent of direction choice.
oldbasis=json.load(open('/scratch/memoozd/rrl/frontier-tac-gradient-projection-20261203/results/records.json'))['basis']
assert meta['eligible_ids']==oldbasis['eligible_ids'] and meta['ks']==oldbasis['ks'] and np.array_equal(np.asarray(meta['eigenvalues']),np.asarray(oldbasis['eigenvalues']))
# Projected and norm controls; evaluation single thread.
for s in (.25,.5,1.,1.5,2.):
 report(f'actual_scale_{s:g}',d*s)
for k in ks:
 x=d-projs[k];rho=norm(projs[k])/norm(d);meta[f'k{k}']=dict(removed=norm(projs[k]),removed_fraction=rho,remaining=norm(x),normalized_gradient_response=(G@x.astype('f')).tolist())
 for s in (.25,.5,1.,1.5,2.):
  report(f'project_k{k}_s{s:g}',x*s,dict(k=k,scale=s,removed_fraction=rho))
  report(f'shrink_k{k}_s{s:g}',matched(d,norm(x))*s)
 for seed in range(2):
  rng=np.random.default_rng(81011+seed);z=rng.normal(size=d.shape);z-=d*(np.dot(z,d)/np.dot(d,d));z/=norm(z)
  r=rho*rho*d+norm(d)*rho*np.sqrt(max(0.,1-rho*rho))*z;y=d-r
  # correction permutation keeps individual tensor correction norms; rescale final effective displacement.
  sh=np.concatenate([rng.permutation(sub) for sub in np.split(projs[k],splits)]);l=matched(d-sh,norm(x))
  for s in (.5,1.,2.):
   report(f'randangle_k{k}_s{s:g}_{seed}',y*s);report(f'layer_shuffle_k{k}_s{s:g}_{seed}',l*s)
# Freeze all directions and diagnostics before scoring any held-out condition.
(out/'directions_pre_eval.json').write_text(json.dumps(dict(conditions=[dict(name=name,norm=float(norm(d)),sha256=hashlib.sha256(d.tobytes()).hexdigest(),extra=extra) for name,d,extra in pending],basis=meta),indent=2))
for name,dd,extra in pending:evaluate_condition(name,dd,extra)
raw.update(rare_ids=rare,training_ids=panel,nontraining_ids=heldout,gradient_basis_roots=np.array([r for r,c in eligible]))
np.savez_compressed(out/'root_trajectories.npz',**raw)
(out/'records.json').write_text(json.dumps(dict(reference_norm=NORM,prestate_hash=h(w0),m_hash=h(m0),v_hash=h(v0),moment_decomposition=decomp,mp_mn_dot=float(np.dot(flat(mp),flat(mn))),basis=meta,conditions=records),indent=2))
print('DONE',len(records),flush=True)
