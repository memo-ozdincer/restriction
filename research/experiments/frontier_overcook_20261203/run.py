import argparse,sys,json,time,itertools,heapq
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
CP=(4,8,16,32,64);WIT=12;COAST=(1,5,20);FAMILIES=('coast','random','extrap','frozen','frozen4','frozen8','ordinary','signed','temp4','temp8','kbest','symmetry')
def copy(w):return {k:v.copy() for k,v in w.items()}
def norm(w,v):return float(np.sqrt(sum(np.sum((x.astype('d')-v[k])**2) for k,x in w.items())))
def train_step(w,m,v,i,bank,coeff,X,bt,kr,rr,rc,pref,anchor=False):
 u=bank[f'rows_{i}'];cnt=bank[f'counts_{i}'][coeff];rows=np.union1d(np.union1d(u,kr),rr);p=bt.prob(bt.logits(w,X[rows])).astype('f');c=np.zeros_like(p);c[np.searchsorted(rows,u)]=cnt
 if anchor:c[np.searchsorted(rows,rr)]+=rc
 g=p*c.sum(1,keepdims=True)-c
 if anchor:g[np.searchsorted(rows,kr)]+=(.1/len(kr))*(p[np.searchsorted(rows,kr)]-pref)
 bt.adam(w,bt.backward(w,X[rows],g),m,v,i+1)
def main(src,out):
 sys.path.insert(0,str(src));import base_train as bt;import evaluate as ev
 d=np.load(src/'train.npz');X=d['states'];T=d['T'];packed=d['packed'];goal=int(d['goal']);forbid=np.zeros(len(X),bool);forbid[d['forbid']]=True
 bank=np.load(P/'bank.npz');kr=bank['kl_rows'];rr=bank['replay_rows'];rc=bank['replay_counts'];base=dict(np.load(src/'failure/initial.npz'));pref=bt.prob(bt.logits(base,X[kr])).astype('f')
 rng=np.random.default_rng(51121);ii=np.sort(rng.choice(len(d['train']),64,False));roots=d['train'][ii];bud=d['budget'][ii];assert not forbid[roots].any()
 act=list(itertools.permutations(range(4),2));index={int(x):i for i,x in enumerate(packed)}
 # symmetry: conjugate matrices: simultaneously permute rows and columns.
 perms=[]
 for pp in [(1,0,3,2),(2,3,0,1),(1,2,3,0)]:
  # target transformed row pp[i], column pp[j]
  y=np.zeros(len(X),np.uint16)
  for i,j in itertools.product(range(4),repeat=2):y|=((packed.astype(np.uint16)>>(4*i+j))&1)<<(4*pp[i]+pp[j])
  sm=np.array([index[int(z)] for z in y]);ainv=np.argsort([act.index((pp[i],pp[j])) for i,j in act]);assert np.all(sm[T]==T[sm][:,np.argsort(ainv)])
  perms.append((sm,ainv))
 logits=lambda w:bt.logits(w,X)
 basez=logits(base)
 rec={};params=[];raw={};clock=time.monotonic()
 for family in FAMILIES:raw[family]={};rec[family]={}
 def proposal(z,n,seed,sm=None,ainv=None,kbest=False):
  rootrows=np.repeat(roots,n);limits=np.repeat(bud,n);a=np.full((len(rootrows),6),-1,np.int8);work=0
  if kbest:
   lp=z.astype('d');lp-=np.logaddexp.reduce(lp,axis=1)[:,None]
   for j,(r,L) in enumerate(zip(roots,bud)):
    heap=[(0.,(),int(r))];got=0
    while got<n:
     neg,path,s=heapq.heappop(heap);work+=1
     if s==goal or len(path)==L:a[j*n+got,:len(path)]=path;got+=1;continue
     for k in range(12):heapq.heappush(heap,(neg-float(lp[s,k]),path+(k,),int(T[s,k])))
  else:
   prob=bt.prob(z);cdf=prob.cumsum(1);cdf[:,-1]=1;cur=rootrows.copy();done=np.zeros(len(cur),bool);u=np.random.default_rng(seed).random((len(cur),6))
   for t in range(6):
    ix=np.flatnonzero((t<limits)&~done);st=cur[ix];choice=(u[ix,t,None]>cdf[st if sm is None else sm[st]]).sum(1)
    if ainv is not None:choice=ainv[choice]
    a[ix,t]=choice;cur[ix]=T[st,choice];done[ix]|=cur[ix]==goal
  # independent packed replay; validity checks every state including endpoint
  cur=rootrows.copy();real=packed[cur].astype(np.uint16).copy();valid=np.ones(len(cur),bool);done=np.zeros(len(cur),bool)
  for t in range(6):
   ix=np.flatnonzero(a[:,t]>=0);assert np.array_equal(ix,np.flatnonzero((t<limits)&~done))
   choice=a[ix,t];old=cur[ix];nxt=T[old,choice];before=real[ix].copy()
   for k,(i,j) in enumerate(act):
    sl=choice==k;before[sl]^=((before[sl]>>(4*i))&15)<<(4*j)
   assert np.array_equal(before,packed[nxt]);real[ix]=before;cur[ix]=nxt;valid[ix]&=~forbid[nxt];done[ix]|=nxt==goal
  return a.reshape(len(roots),n,6),valid.reshape(len(roots),n),done.reshape(len(roots),n),work
 def add(f,c,z,n,sub=0,sm=None,ainv=None,kbest=False):
  a,v,h,work=proposal(z,n,51121+100*c+sub,sm,ainv,kbest=kbest)
  # keep every complete physical candidate and status
  key=f'{c}_{sub}';raw[f][key]=(a,v,h)
  rec[f][key]=dict(proposals=int(v.size),valid=int(v.sum()),hits=int((v&h).sum()),logical=int((a>=0).sum()),partial_heap_expansions=work,policy_rows=0 if f.startswith('frozen') else len(X))
 # replay authentic trajectories full to check endpoint weights
 bt.LR=1.2e-4;snap={}
 for coeff,name in [(0,'ordinary'),(1,'signed')]:
  w=copy(base);m={k:np.zeros_like(x) for k,x in w.items()};v=copy(m)
  for i in range(160):
   old=copy(w);train_step(w,m,v,i,bank,coeff,X,bt,kr,rr,rc,pref)
   c=i+1
   if c in CP+(WIT,):snap[name,c]=(copy(w),copy(m),copy(v),old)
  ref=np.load(src/f'{name}_final.npz');assert all(np.array_equal(w[k],ref[k]) for k in ref.files)
 for c in CP+(WIT,):
  w,m,v,prev=snap['signed',c];z=logits(w);ordz=logits(snap['ordinary',c][0])
  for f,zz in [('frozen',basez),('frozen4',basez/4),('frozen8',basez/8),('ordinary',ordz),('signed',z),('temp4',z/4),('temp8',z/8),('kbest',z)]:add(f,c,zz,48,kbest=f=='kbest')
  for j,n in enumerate(COAST):
   ww,mm,vv=copy(w),copy(m),copy(v);zero={k:np.zeros_like(x) for k,x in w.items()}
   for k in range(n):bt.adam(ww,zero,mm,vv,c+k+1)
   delta=norm(ww,w);dirng=np.random.default_rng(21703+c*100+j);r={k:dirng.standard_normal(x.shape).astype('f') for k,x in w.items()};rnorm=norm(r,zero);rw={k:x+np.float32(delta/rnorm)*r[k] for k,x in w.items()};pn=norm(w,prev);ew={k:x+np.float32(delta/max(pn,1e-30))*(x-prev[k]) for k,x in w.items()}
   params.append(dict(checkpoint=c,steps=n,actual_net_displacement=delta,random_net=norm(rw,w),extrapolated_net=norm(ew,w),last_real_update=pn))
   add('coast',c,logits(ww),16,j);add('random',c,logits(rw),16,j);add('extrap',c,logits(ew),16,j)
   sm,ainv=perms[j];add('symmetry',c,z,16,j,sm,ainv)
  print('discovery cp',c,'seconds',time.monotonic()-clock,flush=True)
 # save all data
 packedraw={'roots':roots,'budgets':bud}
 banks={};coverage={}
 for f in FAMILIES:
  b={r:[] for r in roots};seen={r:set() for r in roots};wseen={r:set() for r in roots}
  for key,(a,v,h) in raw[f].items():
   packedraw[f'{f}/{key}/actions']=a;packedraw[f'{f}/{key}/valid']=v;packedraw[f'{f}/{key}/success']=h
   for j,r in enumerate(roots):
    for seq in a[j,v[j]&h[j]]:
     path=tuple(int(x) for x in seq if x>=0)
     if int(key.split('_')[0])==WIT:wseen[r].add(path);continue
     if path not in seen[r]:seen[r].add(path);b[r].append(path)
  banks[f]={int(r):paths[:16] for r,paths in b.items() if paths}
  coverage[f]=dict(hit_roots=sum(bool(x) for x in seen.values()),unique_paths=sum(map(len,seen.values())),roots=[int(r) for r,s in seen.items() if s],selected_witness_roots=sum(bool(x) for x in wseen.values()),selected_witness_unique_paths=sum(map(len,wseen.values())))
 np.savez_compressed(out/'proposals.npz',**packedraw)
 rival=max((f for f in FAMILIES if f!='coast'),key=lambda f:(coverage[f]['hit_roots'],coverage[f]['unique_paths'],f))
 union=set().union(*(set(coverage[f]['roots']) for f in FAMILIES if f!='coast'));unique=sorted(set(coverage['coast']['roots'])-union)
 common={r:sorted(set(banks['coast'][r])&set(banks[rival].get(r,[]))) for r in banks['coast']};common={r:s for r,s in common.items() if s}
 banks['samehit_a']=common;banks['samehit_b']=common
 outj=dict(params=params,accounting=rec,coverage=coverage,strongest_training_rival=rival,coast_incremental_roots=unique,banks=banks)
 (out/'discovery.json').write_text(json.dumps(outj,indent=2)+'\n')
 print('coverage',coverage,'coast incremental',unique,flush=True)
 # train pristine-positive from each immutable discovery bank, deterministic same root weight and anchors
 bt.LR=4e-5;metrics={}
 for f,b in banks.items():
  w=copy(base);m={k:np.zeros_like(x) for k,x in w.items()};v=copy(m);counts=np.zeros((len(X),12),np.float32)
  for r,paths in b.items():
   for path in paths:
    s=r
    for a in path:counts[s,a]+=1/(len(roots)*len(paths));s=int(T[s,a]);assert not forbid[s]
    assert s==goal
  u=np.flatnonzero(counts.any(1));rows=np.union1d(np.union1d(u,kr),rr);cc=counts[rows].copy();cc[np.searchsorted(rows,rr)]+=rc;history=[]
  for i in range(160):
   old=copy(w);p=bt.prob(bt.logits(w,X[rows])).astype('f');g=p*cc.sum(1,keepdims=True)-cc;ix=np.searchsorted(rows,kr);g[ix]+=(.1/len(kr))*(p[ix]-pref);bt.adam(w,bt.backward(w,X[rows],g),m,v,i+1);history.append(norm(w,old))
  metrics[f]=dict(evaluation=ev.metrics(w),update_norm=history,training_rows=len(rows),train_roots=len(b));bt.save(w,out/f'{f}_distilled.npz')
  print('distill',f,metrics[f]['evaluation']['test']['mean'],metrics[f]['evaluation']['all']['mean'],flush=True)
 assert metrics['samehit_a']==metrics['samehit_b']
 (out/'distill.json').write_text(json.dumps(dict(base=ev.metrics(base),arms=metrics),indent=2)+'\n')
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--source',type=Path,required=True);a.add_argument('--out',type=Path,required=True);p=a.parse_args();p.out.mkdir(exist_ok=False);main(p.source.resolve(),p.out)
