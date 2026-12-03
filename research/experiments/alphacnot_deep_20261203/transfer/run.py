from pathlib import Path
import os,sys,json,hashlib,time,subprocess,itertools
P=Path(__file__).resolve().parent;SRC=P.parent.parent/'standard_discovery_20261203/circuits';sys.path.insert(0,str(SRC));import alpha_access as b
import numpy as np
R=b.R;N=5;b.N=N
sha=lambda x:hashlib.sha256(Path(x).read_bytes()).hexdigest()
F=sorted((R/'Gold Matrices/Card_5').glob('*.npy'));assert len(F)==100
GOLD=[int(sum(int(v)<<j for j,v in enumerate(np.load(f,allow_pickle=False).ravel()))) for f in F];assert len(set(GOLD))==100
rng=np.random.default_rng(846024);id_dist=np.memmap('/tmp/alpha5_dist.bin',mode='r',dtype='u1');ROOTS=GOLD.copy()
while len(ROOTS)<228:
 x=int(rng.integers(1<<25));
 if id_dist[x]!=255 and x not in ROOTS:ROOTS.append(x)
(P/'roots.json').write_text(json.dumps(dict(gold=dict(zip([p.name for p in F],GOLD)),gold_files={p.name:sha(p) for p in F},new=ROOTS[100:]),indent=2))
TMP=Path('/tmp/deep-alpha-transfer');TMP.mkdir(exist_ok=True);(TMP/'roots.txt').write_text('\n'.join(map(str,ROOTS)))
subprocess.run(['clang++','-O3','-std=c++17',str(P/'graph.cpp'),'-o',str(TMP/'graph')],check=True)

def moves(x,act):x=np.asarray(x,np.uint32);return np.stack([x^(((x>>(N*i))&31)<<(N*j)) for i,j in act],axis=-1)
def mat(x):return ((np.asarray(x,np.uint32)[:,None]>>np.arange(25,dtype=np.uint32))&1).astype('f')
def load(file,n,top,goal):
 d=b.Safe(open(file,'rb')).load();cfg=d['config'];assert cfg['n']==n and cfg['topology'].lower()==top.lower() and cfg['activation']=='elu' and cfg['architecture']=='residual' and cfg['observation']=='matrix' and cfg['layers']==9
 assert (cfg.get('terminal_mode',cfg.get('terminal')) in ('identity-only','identity'))==(goal=='id')
 for name,v in d['state']['params'].items():
  assert name in ('V','pi') and len(v)==10
  for x in v.values():assert set(x)=={'w','b'} and all(type(z) is np.ndarray and z.dtype==np.float32 and np.isfinite(z).all() for z in x.values())
 return d['state']['params'],dict(config=cfg,state_update=int(d['state']['update']),sha=sha(file),protocol=d.get('training_protocol'))
def forward(w,state):return np.concatenate([b.forward(w,mat(x)) for x in np.array_split(state,max(1,(len(state)+511)//512))])
def prob(z,temp):z=z.astype('d')/temp;p=np.exp(z-z.max(1,keepdims=True));return p/p.sum(1,keepdims=True)
def dp(p,T,d,kmax=3):
 n=len(d);v=np.zeros((n,kmax+1));v[d==0]=1;pre=v.copy();force=np.zeros(v.shape,bool);act=np.zeros(v.shape,int);good=d[T]==d[:,None]-1;gc=np.full(n,99);gc[d==0]=0;greedy=p.argmax(1)
 for dd in range(1,d.max()+1):
  ids=np.flatnonzero(d==dd);z=T[ids];g=good[ids];q=p[ids];cost=np.where(g,gc[z]+(np.arange(len(p[0]))!=greedy[ids,None]),99);gc[ids]=cost.min(1)
  for k in range(kmax+1):
   v[ids,k]=(q*v[z,k]*g).sum(1)
   if k:
    f=np.where(g,v[z,k-1],-1);aa=f.argmax(1);u=f[np.arange(len(aa)),aa];m=u>v[ids,k];v[ids,k]=np.maximum(v[ids,k],u);act[ids,k]=aa;force[ids,k]=m;pre[ids,k]=np.where(g,pre[z,k-1],0).max(1)
   else:pre[ids,k]=v[ids,k]
 return v,pre,force,act,good,gc

def path(s0,states,act,T,d,p,k,V,F,A,good,goal):
 s=s0;r=[];initial=int(states[s]);truth=[sum((((initial>>(i*N))&31)&x).bit_count()%2<<i for i in range(N)) for x in range(32)]
 while d[s]>0:
  if k and F[s,k]:j=A[s,k];k-=1;forced=True
  else:j=int(np.argmax(np.where(good[s],p[s]*V[T[s],k],-1)));forced=False
  r.append(dict(state=int(states[s]),action=list(act[j]),p=float(p[s,j]),forced=forced,distance=int(d[s])));i,jj=act[j];truth=[v^(((v>>i)&1)<<jj) for v in truth];s=T[s,j]
 for i in range(N):assert truth[1<<i].bit_count()==1
 if goal=='id':assert truth==list(range(32))
 else:assert len(set(truth))==32 and all(sum(truth[1<<i] for i in range(N) if x&(1<<i))==truth[x] for x in range(32))
 return r

def run(top,goal,modes):
 act=list(itertools.permutations(range(5),2)) if top=='ALL' else ([(i,j) for i0 in range(4) for i,j in [(i0,i0+1),(i0+1,i0)]] if top=='L' else [(0,1),(1,0),(1,2),(2,1),(1,3),(3,1),(3,4),(4,3)])
 pathD=TMP/f'{top}-{goal}-dist.bin';pathU=TMP/f'{top}-{goal}-union.bin';subprocess.run([str(TMP/'graph'),top,goal,str(TMP/'roots.txt'),str(pathD),str(pathU)],check=True);D=np.memmap(pathD,mode='r',dtype='u1');U=np.fromfile(pathU,np.uint32);assert list(U[:228])==ROOTS;states=U[np.argsort(D[U],kind='stable')];d=D[states].astype(int);lookup=np.full(1<<25,-1,np.int32);lookup[states]=np.arange(len(states));gid=lookup[ROOTS];nei=moves(states,act);opt=D[nei]==d[:,None]-1;T=lookup[nei];assert np.all(T[opt]>=0);T[~opt]=np.broadcast_to(np.arange(len(states))[:,None],T.shape)[~opt];out={}
 for mode in modes:
  file=R/'trained_models/Card_5'/mode/f'alphacnot_5{top}_{goal}.pkl';w,meta=load(file,N,top,goal);z=forward(w['pi'],states);assert z.shape==(len(states),len(act));p=prob(z,1);v,pre,f,a,g,gc=dp(p,T,d);controls={}
  for key,pp in [('uniform',np.full(p.shape,1/len(act))),('temp2',prob(z,2)),('temp4',prob(z,4))]:controls[key]=dp(pp,T,d)[0][gid].tolist()
  rows=[]
  for i,s in enumerate(gid):
   row=dict(root=int(states[s]),distance=int(d[s]),native=v[s].tolist(),prefix=pre[s].tolist(),greedy_edits=int(gc[s]),controls={k:vv[i] for k,vv in controls.items()});rows.append(row)
  # All representative q0<.001 q2>.9 witnesses plus 10 largest access changes; no model selection.
  for i in set(np.flatnonzero((v[gid,0]<.001)&(v[gid,2]>.9)).tolist()+np.argsort(v[gid,2]-v[gid,0])[-10:].tolist()):rows[i]['witness']=path(gid[i],states,act,T,d,p,2,v,f,a,g,goal)
  summaries={}
  for key,sl in [('gold',slice(100)),('new',slice(100,None))]:
   ids=gid[sl];sel=(v[ids,0]<.001)&(v[ids,2]>.9);summaries[key]=dict(n=len(ids),distance_range=[int(d[ids].min()),int(d[ids].max())],native_mean=v[ids].mean(0).tolist(),prefix_mean=pre[ids].mean(0).tolist(),rare2=int(sel.sum()),rare2_and_prefix2low=int((sel&(pre[ids,2]<.9)).sum()),rare2_1low=int((sel&(v[ids,1]<.9)).sum()),rare2_temp4_q0_low=int((sel&(np.asarray(controls['temp4'])[sl,0]<.01)).sum()),uniform=np.asarray(controls['uniform'])[sl].mean(0).tolist(),temp2=np.asarray(controls['temp2'])[sl].mean(0).tolist(),temp4=np.asarray(controls['temp4'])[sl].mean(0).tolist())
  out[mode]=dict(meta=meta,summary=summaries,rows=rows);print(top,goal,mode,summaries,flush=True)
 (P/f'{top}-{goal}.json').write_text(json.dumps(dict(union=len(U),distance_sha256=sha(pathD),union_sha256=sha(pathU),actions=act,models=out),indent=2))
if __name__=='__main__':
 for top in ['L','T','ALL']:
  for goal in ['id','perm']:
   modes=[('top-id' if goal=='id' else 'top-perm')] if top!='ALL' else [('identity-' if goal=='id' else 'perm-')+x for x in ('mix','inf')]
   run(top,goal,modes)
