import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import argparse, copy, hashlib, json, time
from pathlib import Path
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp
import numpy as np
from scipy.sparse import csr_matrix
import baseline as b
from graph import *
HIDDEN=32;TICKS=3
def digest_arrays(xs):
 h=hashlib.sha256()
 for x in xs:h.update(np.asarray(x).tobytes())
 return h.hexdigest()
class Policy:
 def __init__(self,seed):
  old=b.Policy(seed);r=np.random.default_rng(seed+40000)
  self.w=[old.w[0],old.w[1],old.w[2],old.w[3],(r.standard_normal((32,32))*.1).astype('f')]
  self.m=[np.zeros_like(w) for w in self.w];self.v=[np.zeros_like(w) for w in self.w];self.n=0
 def forward(self,s,eps=None,cache=False):
  x=b.F[s].astype('f');base=x@self.w[0]+self.w[1];h=np.zeros((len(s),32),'f');hist=[]
  for k in range(TICKS):
   prev=h;z=np.tanh(base+h@self.w[4])
   if cache:hist.append((prev,z))
   h=z if eps is None else z+eps[:,k]
  logits=h@self.w[2]+self.w[3];logits[b.T[s]<0]=-1e9
  p=np.exp(logits-logits.max(1,keepdims=True));p/=p.sum(1,keepdims=True)
  return (p,x,h,hist) if cache else p
 def grads(self,s,a,adv,eps,n):
  p,x,h,hist=self.forward(s,eps,True);z=-p;z[np.arange(len(a)),a]+=1;z*=adv[:,None]/n
  g=[np.zeros_like(w) for w in self.w];g[2]=h.T@z;g[3]=z.sum(0);dh=z@self.w[2].T
  for prev,z in reversed(hist):
   u=dh*(1-z*z);g[0]+=x.T@u;g[1]+=u.sum(0);g[4]+=prev.T@u;dh=u@self.w[4].T
  return g
 def train(self,s,a,adv,eps):
  n=len(s);g=[np.zeros_like(w) for w in self.w]
  for j in range(0,n,4096):
   sl=slice(j,j+4096);gs=self.grads(s[sl],a[sl],adv[sl],None if eps is None else eps[sl],n)
   for i in range(len(g)):g[i]+=gs[i]
  if not any(np.any(v!=0) for v in g):return False
  self.n+=1
  for i in range(len(g)):
   self.m[i]=.9*self.m[i]+.1*g[i];self.v[i]=.999*self.v[i]+.001*g[i]*g[i]
   self.w[i]+=.008*(self.m[i]/(1-.9**self.n))/(np.sqrt(self.v[i]/(1-.999**self.n))+1e-8)
  return True
 def digest(self):return digest_arrays(self.w+self.m+self.v+[np.array(self.n)])
 def save(self,path):np.savez_compressed(path,**{f'w{i}':w for i,w in enumerate(self.w)})
def rollout(p,roots,uniforms,noise=None):
 H,B=uniforms.shape;s=roots.copy();S=np.full((H,B),-1,np.int32);A=np.full((H,B),-1,np.int8);won=np.zeros(B,bool);peak=b.L[s].copy();entry=b.LOW[s]>=0;R=np.zeros((H,B),'f');rep=0
 for t in range(H):
  ix=np.flatnonzero(~won)
  if not len(ix):break
  S[t,ix]=s[ix];prob=p.forward(s[ix],None if noise is None else noise[t,ix]);c=np.cumsum(prob,axis=1,dtype='d');act=(c<uniforms[t,ix,None]*c[:,-1:]).sum(1)
  assert np.all(b.T[s[ix],act]>=0)
  A[t,ix]=act;s[ix]=b.T[s[ix],act];peak[ix]=np.maximum(peak[ix],b.L[s[ix]]);entry[ix]|=b.LOW[s[ix]]>=0
  done=b.L[s[ix]]==2;won[ix[done]]=True;R[t,ix[done]]=1
 for i in np.flatnonzero(won):
  seq=A[:,i][A[:,i]>=0].tolist();v=replay(b.ST[roots[i]],seq,11);assert length(v)==2 and v[0].lower()!=v[1].lower();rep+=len(seq)
 return dict(S=S,A=A,R=R,won=won,peak=peak,entry=entry,replay=rep)
def phase(p,seed,start,end,sigma):
 rng=np.random.default_rng(seed+700003+start);pr=np.random.default_rng(seed+900003+start)
 roots_h=[z['root'] for z in b.BANK if z['split']=='train' and z['label']!='moderate'];roots_m=[z['root'] for z in b.BANK if z['split']=='train' and z['label']=='moderate'];cnt=defaultdict(int);logs=[]
 task_hash=hashlib.sha256();noise_hash=hashlib.sha256();action_hash=hashlib.sha256()
 for u in range(start,end):
  tr=np.random.default_rng(seed*100003+u);roots=np.repeat(tr.choice(roots_h,4).tolist()+tr.choice(roots_m,4).tolist(),32).astype(np.int32)
  uniforms=rng.random((64,256));eps=pr.standard_normal((64,256,TICKS,32),dtype='f');task_hash.update(roots.tobytes());noise_hash.update(eps.tobytes());action_hash.update(uniforms.tobytes())
  pert=eps*sigma if sigma else None;r=rollout(p,roots,uniforms,pert);ret=np.cumsum(r['R'][::-1],axis=0)[::-1];adv=np.zeros_like(ret)
  for g in range(8):
   sl=slice(g*32,(g+1)*32);v=ret[:,sl];adv[:,sl]=v-v.mean(axis=1,keepdims=True);cnt['mixed_groups']+=int(np.any(v[0]!=v[0,0]))
  active=r['S']>=0;cnt['updates']+=int(p.train(r['S'][active],r['A'][active],adv[active],None if pert is None else pert[active]));cnt['successes']+=int(r['won'].sum());cnt['hard_success']+=int(r['won'][:128].sum());cnt['moderate_success']+=int(r['won'][128:].sum());cnt['padded_slots']+=64*256;cnt['active_calls']+=int(active.sum());cnt['replay_moves']+=r['replay']
  if (u+1)%100==0:logs.append(dict(update=u+1,**cnt))
 return dict(counts=dict(cnt),logs=logs,task_hash=task_hash.hexdigest(),noise_hash=noise_hash.hexdigest(),action_hash=action_hash.hexdigest())
def exact(p):
 N=len(b.ST);ix=np.flatnonzero(b.T.ravel()>=0);row=ix//12;col=b.T.ravel()[ix];goal=b.L==2;low=b.LOW>=0
 probs=np.concatenate([p.forward(np.arange(i,min(i+8192,N))) for i in range(0,N,8192)]).astype('d');probs/=probs.sum(1,keepdims=True);pm=csr_matrix((probs.ravel()[ix],(row,col)),shape=(N,N))
 val=goal.astype('d');ent=low.astype('d');hit=(b.L>=11).astype('d');horizons={}
 for k in range(1,129):
  val=pm@val;val[goal]=1;ent=pm@ent;ent[low]=1;hit=pm@hit;hit[b.L>=11]=1
  if k in (32,64,128):
   assert np.all(ent+1e-12>=val)
   ct={b.canon(b.ST[t['root']]):t for t in b.BANK if t['label']=='barrier'}
   ids=np.flatnonzero((b.L==10)&(b.LOW<0));full=[dict(root=int(i),rep=int(i)==ct[b.canon(b.ST[i])]['root'],pair=ct[b.canon(b.ST[i])]['pair'],win=float(val[i]),entry=float(ent[i]),hit11=float(hit[i])) for i in ids if ct[b.canon(b.ST[i])]['split']=='test']
   rows=[dict(root=t['root'],split=t['split'],label=t['label'],win=float(val[t['root']]),entry=float(ent[t['root']]),hit11=float(hit[t['root']])) for t in b.BANK]
   horizons[str(k)]=dict(rows=rows,full=full)
 return horizons
def prefix_worker(seed):
 start=time.time();p=Policy(seed);common=phase(p,seed,0,600,0);fork=p.digest();q0=exact(p);p.save(OUT/f'{seed}-fork.npz');result=dict(seed=seed,common=common,fork=fork,frozen=q0,seconds=time.time()-start)
 (OUT/f'{seed}-prefix.json').write_text(json.dumps(result,indent=2))
 print("prefix",seed,result['seconds'],flush=True);return seed,p,fork
def suffix_worker(job):
 seed,p,fork,mode,sigma=job;start=time.time();q=copy.deepcopy(p);assert q.digest()==fork;r=phase(q,seed,600,1500,sigma);q.save(OUT/f'{seed}-{mode}.npz')
 r['eval']=exact(q);r.update(final_digest=q.digest(),fork=fork,seed=seed,mode=mode,seconds=time.time()-start);(OUT/f'{seed}-{mode}.json').write_text(json.dumps(r,indent=2));print(mode,seed,r['seconds'],flush=True)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,default=Path('results'));a=ap.parse_args();OUT=a.out;OUT.mkdir(exist_ok=True);b.CAP=11;b.ST,b.T,b.L=graph(11);b.BANK,b.D,b.LOW=make_bank(b.ST,b.T,b.L,11);b.F=b.encode(b.ST);ref=json.loads(Path('reference_bank.json').read_text());assert b.BANK==ref['tasks'] and hashlib.sha256(b.T.tobytes()).hexdigest()==ref['transition_sha256']
 with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as ex:pre=list(ex.map(prefix_worker,(42,43,44,45)))
 jobs=[(*r,m,s) for r in pre for m,s in [('ordinary',0),('noise10',.1),('noise30',.3)]]
 with ProcessPoolExecutor(12,mp_context=mp.get_context('fork')) as ex:list(ex.map(suffix_worker,jobs))
