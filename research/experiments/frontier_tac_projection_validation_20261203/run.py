"""Fixed-checkpoint TAC validation with original trajectory and exact disjoint evaluation."""
import os,sys,json,hashlib,time,math,argparse
from pathlib import Path
import numpy as np
from contextlib import nullcontext
a=argparse.ArgumentParser();a.add_argument('--prior',type=Path,required=True);a.add_argument('--scale',type=int,choices=(1,3),required=True);a.add_argument('--pre',type=int,choices=(5,15,25,35),required=True);a.add_argument('--out',type=Path,required=True);args=a.parse_args();prior=args.prior.resolve();out=args.out;out.mkdir(exist_ok=False)
sys.path.insert(0,str(prior/'source'))
import base_train as bt
import evaluate as ev
bt.LR=4e-5*args.scale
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
# Verify training-only competency exactly using the original closure and call shape.
origclosure=set(panel.tolist());front=list(origclosure)
for x in front:
 for y in ev.T[x]:
  if ev.dist[y]==ev.dist[x]-1 and int(y) not in origclosure:origclosure.add(int(y));front.append(int(y))
crows=np.array(sorted(origclosure));cq=np.zeros(n)
def train_comp(w):
 p=bt.prob(bt.logits(w,X[crows]));cq.fill(0);cq[ev.goal]=1
 for dd in range(1,int(ev.dist[panel].max())+1):
  z=np.flatnonzero(ev.dist[crows]==dd);r=crows[z];t=ev.T[r];cq[r]=(p[z]*cq[t]*(ev.dist[t]==dd-1)).sum(1)
 return float(cq[panel].mean())
# exact authenticate original trajectory plus historical moment decomposition through actual history.
w0=cp(ref);m0=zeros(w0);v0=zeros(w0);mp=zeros(w0);mn=zeros(w0);decomp=[];snap=None
original=json.load(open(prior/f'results/signed_{args.scale}/report.json'))
error={k:0. for k in ('grad','update','metrics','competence')}
for i,row in enumerate(original['history']):
 if i==args.pre-1:snap=tuple(cp(z) for z in (w0,m0,v0,mp,mn));predecomp=list(decomp)
 gp=grad(w0,i,'pos');gn=grad(w0,i,'neg');gs=grad(w0,i,'signed')
 for k in w0:
  mp[k]*=.9;mp[k]+=.1*gp[k];mn[k]*=.9;mn[k]+=.1*gn[k]
 old=cp(w0);bt.adam(w0,gs,m0,v0,i+1)
 error['competence']=max(error['competence'],abs(train_comp(w0)-row['training_competence']));error['grad']=max(error['grad'],abs(norm(gs)-row['gradient_norm']));error['update']=max(error['update'],abs(norm(delta(w0,old))-row['update_norm']))
 if (i+1)%40==0:
  mm=ev.metrics(w0);target=original['metrics'][str(i+1)]
  for k in mm:
   for field in ('mean','q01','q90','greedy_exact'):
    error['metrics']=max(error['metrics'],abs(mm[k][field]-target[k][field]))
 decomp.append(dict(step=i+1,pos_grad=norm(gp),neg_grad=norm(gn),signed_grad=norm(gs),pos_m=norm(mp),neg_m=norm(mn),signed_m=norm(m0),m_error=norm({k:mp[k]+mn[k]-m0[k] for k in w0})))
final=dict(np.load(prior/f'results/signed_{args.scale}/final.npz'))
assert all(np.array_equal(final[k],w0[k]) for k in w0) and max(error.values())<1e-9,error
w0,m0,v0,mp,mn=snap;decomp=predecomp
auth=dict(scale=args.scale,pre=args.pre,final_hash=h(final),pre_hash=h(w0),m_hash=h(m0),v_hash=h(v0),error=error)
(out/'auth.json').write_text(json.dumps(auth,indent=2))
print('AUTH',auth,flush=True)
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
raw={};records=[];pending=[]
def wfrom(d):return {k:x.astype(w0[k].dtype) for k,x in unflat(wflat+d).items()}
def report(name,d,extra=None):
 pending.append((name,d.copy(),extra))
def evaluate_condition(name,d,extra=None):
 w=wfrom(d);q,e,_=metric(w);raw[name+'_q']=q;raw[name+'_greedy']=e
 r=dict(name=name,norm=norm(delta(w,w0)),extra=extra)
 for label,ix in [('rare',rare),('broad',np.arange(n)),('nonanchor',nonanchor),('training',panel),('nontraining',heldout),('strict_nontraining',strict)]:
  r[label+'_q']=float(q[ix].mean()) if len(ix) else None;r[label+'_greedy']=int(e[ix].sum());r[label+'_n']=len(ix)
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
 gg=zeros(w) if mode=='zero' else grad(w0,args.pre-1,mode)
 ds={}
 for j in range(1,12):
  bt.adam(w,gg if j==1 else zeros(w),m,v,args.pre-1+j)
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
anchor_closure=np.unique(np.concatenate([c for _,c in eligible])) if eligible else np.array([],dtype=int)
nonanchor=np.setdiff1d(np.arange(n),anchor_closure)
archive=np.load(prior/'source/failure/raw.npz')
excluded=np.unique(np.concatenate((data['train'],data['easy'],panel,rare,gold,archive['roots'].ravel(),anchor_closure,*[bank[f'rows_{i}'] for i in range(160)])))
pool=np.setdiff1d(np.arange(n),excluded);rng=np.random.default_rng(9431)
heldout=np.sort(rng.choice(pool,min(len(pool),512),replace=False))
anchor_no_goal=set(anchor_closure.tolist())-{ev.goal}
strict=np.array([r for r in heldout if not anchor_no_goal.intersection(closure(r).tolist())],dtype=int)
print('strict scoring IDs',len(nonanchor),len(heldout),len(strict),'eligible',len(eligible),flush=True)
# d q(root) / d logits at reachable states; exact DP derivative of true native shortest-hit q.
def qgrad(root,c):
 adj=np.zeros(n);adj[root]=1.
 for dh in range(int(ev.dist[root]),0,-1):
  rows=c[ev.dist[c]==dh];t=ev.T[rows];good=ev.dist[t]==dh-1
  np.add.at(adj,t[good],(adj[rows,None]*p0[rows])[good])
 rows=c[c!=ev.goal];t=ev.T[rows];good=ev.dist[t]==ev.dist[rows,None]-1
 vals=q0[t]*good;g=(adj[rows,None]*p0[rows]*(vals-q0[rows,None])).astype('f')
 return flat(bt.backward(w0,X[rows],g))
# No rank adaptation; report base controls even in depleted trajectory.
gn=[];rank=0;meta=dict(eligible_ids=[r for r,c in eligible],anchor_closure_ids=anchor_closure.tolist(),rank=0)
if len(eligible)>=32:
 G=np.empty((len(eligible),len(wflat)),dtype='f')
 for i,(r,c) in enumerate(eligible):
  g=qgrad(r,c);gn.append(float(norm(g)));G[i]=g/max(norm(g),1e-30)
 gram=G@G.T;eig,U=np.linalg.eigh(gram.astype('d'));order=np.argsort(eig)[::-1];eig=eig[order];U=U[:,order];rank=int((eig>1e-8).sum())
 meta.update(gradient_norm=gn,eigenvalues=eig.tolist(),rank=rank)
 if rank>=32:
  Q=(G.T@U[:,:32].astype('f')/np.sqrt(eig[:32]).astype('f')).astype('d');Q,_=np.linalg.qr(Q,mode='reduced')
  d=dir['zero','mpos',11];full=dir['zero','native',11];proj=Q@(Q.T@d);fproj=Q@(Q.T@full);x=d-proj;fx=full-fproj;rho=norm(proj)/max(norm(d),1e-30)
  s=1.5
  report('combined',x*s,dict(k=32,scale=s,removed_fraction=rho))
  report('full_projection',fx*s)
  report('positive_scaled',d*s)
  report('positive_same_norm',matched(d,norm(x))*s)
  report('full_same_norm',matched(full,norm(x))*s)
  for seed in range(2):
   rng=np.random.default_rng(81011+seed);z=rng.normal(size=d.shape);z-=d*(np.dot(z,d)/np.dot(d,d));z/=norm(z)
   r=rho*rho*d+norm(d)*rho*np.sqrt(max(0.,1-rho*rho))*z;y=d-r
   sh=np.concatenate([rng.permutation(sub) for sub in np.split(proj,splits)]);l=matched(d-sh,norm(x))
   report(f'randangle_{seed}',y*s);report(f'layer_shuffle_{seed}',l*s)
  meta.update(removed_fraction=rho,normalized_response_before=(G@d.astype('f')).tolist(),normalized_response_after=(G@x.astype('f')).tolist())
# Freeze all directions and diagnostics before scoring any held-out condition.
(out/'directions_pre_eval.json').write_text(json.dumps(dict(conditions=[dict(name=name,norm=float(norm(d)),sha256=hashlib.sha256(d.tobytes()).hexdigest(),extra=extra) for name,d,extra in pending],basis=meta),indent=2))
for name,dd,extra in pending:evaluate_condition(name,dd,extra)
raw.update(rare_ids=rare,training_ids=panel,nontraining_ids=heldout,gradient_basis_roots=np.array([r for r,c in eligible]),anchor_closure=anchor_closure,nonanchor_ids=nonanchor,strict_nontraining_ids=strict)
np.savez_compressed(out/'root_trajectories.npz',**raw)
(out/'records.json').write_text(json.dumps(dict(auth=auth,reference_norm=NORM,prestate_hash=h(w0),m_hash=h(m0),v_hash=h(v0),moment_decomposition=decomp,mp_mn_dot=float(np.dot(flat(mp),flat(mn))),basis=meta,conditions=records),indent=2))
print('DONE',len(records),flush=True)
