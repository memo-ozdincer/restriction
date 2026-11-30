import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import argparse, copy, json, time, hashlib
from pathlib import Path
from collections import defaultdict,Counter
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
import numpy as np
from scipy.sparse import csr_matrix
import env

SEEDS=range(42,46);H=24;PRE=600;POST=900;N=256;B=256
MODES=('ordinary','own','peer','own-switch','peer-switch')
def setup(kind):
 global K,ST,T,D,F,BANK,TRAIN,TEST,IDS,ORBIT,ALLTEST,META
 K=kind;ST,T,D,F=env.graph(kind)
 rng=np.random.default_rng(20261201)
 mod=[2,3,4];hard=[6,7,8] if kind=='linear4' else [5,6,7]
 groups={};orb=np.array([0]*len(ST),np.int32)
 for i,s in enumerate(ST):
  c=env.canon(kind,s);orb[i]=groups.setdefault(c,len(groups))
 ORBIT=orb;used=set();BANK=[]
 for d in sorted(mod+hard,reverse=True):
  candidates=rng.permutation(np.flatnonzero(D==d))
  selected=[]
  per=3 if kind=='linear4' and d==2 else 10 if kind=='linear4' and d==3 else 11 if kind=='linear4' and d==4 else 8
  for r in candidates:
   if int(orb[r]) in used:continue
   used.add(int(orb[r]));selected.append(int(r))
   if len(selected)==2*per:break
  assert len(selected)==2*per,(kind,d,len(selected))
  for i,r in enumerate(selected):
   BANK.append(dict(root=r,words=ST[r],distance=int(d),label='moderate' if d in mod else 'hard',split='train' if i<per else 'test',orbit=int(orb[r])))
 TRAIN=[t for t in BANK if t['split']=='train'];TEST=[t for t in BANK if t['split']=='test'];IDS={q['root'] for q in TRAIN}
 ALLTEST=~np.isin(orb,[q['orbit'] for q in TRAIN])
 META=dict(kind=kind,graph_states=len(ST),transition_sha256=hashlib.sha256(T.tobytes()).hexdigest(),distance_counts=np.bincount(D).tolist(),orbit_count=len(groups),tasks=BANK,padded_collection=N*len(TRAIN)*H,training_updates=[PRE,POST],horizon=H,source_episodes=N,seed=list(SEEDS),groups=8,group_size=32,hidden=64,lr=.008)

class Policy:
 def __init__(self,seed):
  rng=np.random.default_rng(seed);er=lambda shape:(rng.standard_normal(shape)*.1).astype(np.float32)
  self.w=[er((F.shape[1],64)),np.zeros(64,np.float32),er((64,12)),np.zeros(12,np.float32)]
  self.m=[np.zeros_like(w) for w in self.w];self.v=[np.zeros_like(w) for w in self.w];self.n=0
 def probs(self,s,back=False):
  x=F[s];h=np.tanh(x@self.w[0]+self.w[1]);z=h@self.w[2]+self.w[3];z-=z.max(1,keepdims=True);p=np.exp(z);p/=p.sum(1,keepdims=True)
  return (p,x,h) if back else p
 def train(self,s,a,adv):
  g=[np.zeros_like(w) for w in self.w]
  for i in range(0,len(s),4096):
   p,x,h=self.probs(s[i:i+4096],True);z=-p;z[np.arange(len(p)),a[i:i+4096]]+=1;z*=adv[i:i+4096,None]/len(s)
   g[2]+=h.T@z;g[3]+=z.sum(0);u=(z@self.w[2].T)*(1-h*h);g[0]+=x.T@u;g[1]+=u.sum(0)
  if not any(np.any(q) for q in g):return False
  self.n+=1
  for i in range(4):
   self.m[i]=.9*self.m[i]+.1*g[i];self.v[i]=.999*self.v[i]+.001*g[i]*g[i]
   self.w[i]+=.008*(self.m[i]/(1-.9**self.n))/(np.sqrt(self.v[i]/(1-.999**self.n))+1e-8)
  return True
 def digest(self):return hashlib.sha256(b''.join(x.tobytes() for x in self.w+self.m+self.v)+str(self.n).encode()).hexdigest()
 def save(self,path):np.savez_compressed(path,**{f'w{i}':v for i,v in enumerate(self.w)})

def rollout(p,roots,starts,prefix,rng):
 n=len(roots);s=starts.copy();depth=np.array([len(x) for x in prefix]);S=np.full((H,n),-1,np.int32);A=np.full((H,n),-1,np.int8);win=np.zeros(n,bool)
 calls=0;rep=0
 for h in range(H):
  ix=np.flatnonzero(~win&(h+depth<H))
  if not len(ix):break
  x=s[ix];S[h,ix]=x;P=p.probs(x);c=np.cumsum(P,axis=1,dtype=np.float64);a=(c<rng.random((len(ix),1))*c[:,-1:]).sum(1)
  A[h,ix]=a;s[ix]=T[x,a];win[ix]|=s[ix]==0;calls+=len(ix)
 for i in np.flatnonzero(win):
  seq=prefix[i]+A[:,i][A[:,i]>=0].tolist();assert env.replay(K,ST[roots[i]],seq)==ST[0];rep+=len(seq)
 return S,A,win,calls,rep

def phase(p,seed,start,end,mode,own=None,peer=None,rng=None):
 rng=np.random.default_rng(seed+700003+start) if rng is None else rng;tot=Counter();uses=Counter();logs=[]
 hard=[q['root'] for q in TRAIN if q['label']=='hard'];mod=[q['root'] for q in TRAIN if q['label']=='moderate']
 for u in range(start,end):
  rr=np.random.default_rng(seed*100003+u);grp=rr.choice(hard,4).tolist()+rr.choice(mod,4).tolist();roots=np.repeat(grp,32).astype(np.int32)
  starts=roots.copy();pref=[[] for _ in roots];branched=np.zeros(8,bool)
  if mode!='ordinary':
   for g in [0,1,4,5]:
    bank=(own if mode=='own' else peer)[grp[g]]
    if not bank:continue
    r=np.random.default_rng(seed*100003+u*17+g+282941);ds=sorted(bank);d=ds[r.integers(len(ds))];row=bank[d][r.integers(len(bank[d]))]
    starts[g*32:(g+1)*32]=row['state'];pref[g*32:(g+1)*32]=[row['prefix']]*32;branched[g]=True;uses[(grp[g],d,row['seed'])]+=32
  S,A,win,calls,rep=rollout(p,roots,starts,pref,rng);v=win.astype(np.float32).reshape(8,32);adv=(v-v.mean(1,keepdims=True)).ravel();active=S>=0
  tot['updates']+=p.train(S[active],A[active],np.broadcast_to(adv,S.shape)[active]);tot['mixed_groups']+=int(np.count_nonzero((v.sum(1)>0)&(v.sum(1)<32)));tot['success']+=int(win.sum());tot['active_calls']+=calls;tot['padded_slots']+=B*H;tot['verified_prefix_suffix_moves']+=rep;tot['restored_episodes']+=int(branched.sum())*32;tot['restored_prefix_moves']+=sum(map(len,pref));tot['restored_success']+=int((win&np.repeat(branched,32)).sum())
  if (u+1)%100==0:logs.append(dict(update=u+1,**tot))
 return dict(tot),logs,[dict(root=r,depth=d,source=s,n=n) for (r,d,s),n in sorted(uses.items())]

def common_job(seed):
 p=Policy(seed);tot,logs,_=phase(p,seed,0,PRE,'ordinary');p.save(OUT/f'{K}-seed{seed}-common.npz')
 rows=[];counts={};rng=np.random.default_rng(104102+seed)
 for t in TRAIN:
  r=t['root'];roots=np.full(N,r,np.int32);S,A,win,calls,rep=rollout(p,roots,roots.copy(),[[] for _ in roots],rng);counts[r]=dict(n=N,wins=int(win.sum()),active=calls,replay_moves=rep)
  for i in np.flatnonzero(win):
   seq=A[:,i][A[:,i]>=0].tolist()
   if len(seq)<2:continue
   d=int(rng.integers(1,len(seq)));s=int(S[d,i]);assert env.replay(K,ST[r],seq[:d])==ST[s]
   rows.append(dict(seed=seed,root=r,state=s,depth=d,prefix=seq[:d],suffix=seq[d:]))
 return dict(seed=seed,rows=rows,counts=counts,common=tot,logs=logs,fork=p.digest(),padded=N*len(TRAIN)*H)

def matched(seed):
 own=defaultdict(lambda:defaultdict(list));peer=defaultdict(lambda:defaultdict(list))
 for src in SOURCES:
  bank=own if src['seed']==seed else peer
  for z in src['rows']:bank[z['root']][z['depth']].append(z)
 o=defaultdict(dict);p=defaultdict(dict);stats=[];rng=np.random.default_rng(227771+seed)
 for q in TRAIN:
  r=q['root'];rr=[]
  for d in sorted(set(own[r])&set(peer[r])):
   x,y=own[r][d],peer[r][d];k=min(len(x),len(y))
   for bank,vals in [(o,x),(p,y)]:bank[r][d]=[vals[i] for i in rng.choice(len(vals),k,replace=False)]
   xs={z['state'] for z in o[r][d]};ys={z['state'] for z in p[r][d]}
   rr.append(dict(depth=d,count=k,own_unique=len(xs),peer_unique=len(ys),shared_unique=len(xs&ys)))
  stats.append(dict(root=r,own=sum(map(len,own[r].values())),peer=sum(map(len,peer[r].values())),strata=rr))
 return o,p,stats

def evaluate(p,seed):
 rng=np.random.default_rng(seed+888);rows=[]
 for q in BANK:
  r=q['root'];roots=np.full(N,r,np.int32);S,A,win,calls,rep=rollout(p,roots,roots.copy(),[[] for _ in roots],rng)
  row=dict(**q,n=N,wins=int(win.sum()),calls=calls,verified_moves=rep)
  for name,mask in [('winning',win),('failed',~win)]:
   ix=np.flatnonzero(mask)
   if len(ix):row[name]=A[:,ix[0]][A[:,ix[0]]>=0].tolist()
  rows.append(row)
 P=np.concatenate([p.probs(np.arange(i,min(i+8192,len(ST)))) for i in range(0,len(ST),8192)],axis=0).astype(np.float64);P/=P.sum(1,keepdims=True)
 M=csr_matrix((P.ravel(),(np.repeat(np.arange(len(ST)),12),T.ravel())),shape=(len(ST),len(ST)))
 v=(D==0).astype(float)
 for _ in range(H):v=M@v;v[0]=1
 for row in rows:row['exact']=float(v[row['root']])
 by_depth=[]
 for d in range(1,int(D.max())+1):
  ix=np.flatnonzero((D==d)&ALLTEST);by_depth.append(dict(distance=d,n=len(ix),success=float(v[ix].mean()),reliable=float((v[ix]>=.5).mean())))
 return rows,by_depth,v

def work(arg):
 seed,mode=arg;start=time.monotonic();p=Policy(seed);phase(p,seed,0,PRE,'ordinary')
 src=next(s for s in SOURCES if s['seed']==seed);assert p.digest()==src['fork']
 o,peer,stats=matched(seed);extra=src['padded']//(B*H);assert extra*B*H==src['padded']
 first=POST*2//3; rng=np.random.default_rng(seed+700003+PRE)
 t1,l1,u1=phase(p,seed,PRE,PRE+first,mode.replace('-switch',''),o,peer,rng)
 switch=p.digest(); swrows,swdepth,swv=evaluate(p,seed);p.save(OUT/f'{K}-seed{seed}-{mode}-switch.npz')
 t2,l2,u2=phase(p,seed,PRE+first,PRE+POST+(extra if mode=='ordinary' else 0),'ordinary' if mode.endswith('-switch') else mode,o,peer,rng)
 tot=dict(Counter(t1)+Counter(t2));rows,by_depth,v=evaluate(p,seed);p.save(OUT/f'{K}-seed{seed}-{mode}.npz')
 d=dict(kind=K,seed=seed,mode=mode,fork=src['fork'],switch_digest=switch,first_total=t1,last_total=t2,total=tot,logs=l1+l2,uses=u1+u2,support=stats,collection_padded=src['padded'],switch_evaluation=swrows,switch_full_depth=swdepth,evaluation=rows,full_depth=by_depth,elapsed=time.monotonic()-start)
 (OUT/f'{K}-seed{seed}-{mode}.json').write_text(json.dumps(d,indent=2));np.savez_compressed(OUT/f'{K}-seed{seed}-{mode}-exact.npz',v=v,swv=swv)
 return seed,mode,d['elapsed']

def main():
 global OUT,SOURCES,PRE,POST,N
 a=argparse.ArgumentParser();a.add_argument('--out',required=True,type=Path);a.add_argument('--smoke',action='store_true');args=a.parse_args();OUT=args.out;OUT.mkdir(parents=True,exist_ok=True)
 if args.smoke:PRE=2;POST=3;N=16
 for kind in ('linear4','perm3'):
  setup(kind);(OUT/f'{K}-metadata.json').write_text(json.dumps(META,indent=2));np.savez_compressed(OUT/f'{K}-graph-audit.npz',distance=D,orbit=ORBIT,alltest=ALLTEST)
  with ProcessPoolExecutor(4,mp_context=get_context('fork')) as p:SOURCES=list(p.map(common_job,SEEDS))
  (OUT/f'{K}-source.json').write_text(json.dumps(SOURCES,separators=(',',':')))
  with ProcessPoolExecutor(20,mp_context=get_context('fork')) as p:
   for result in p.map(work,[(s,m) for s in SEEDS for m in MODES]):print(kind,'done',result,flush=True)
if __name__=='__main__':main()
