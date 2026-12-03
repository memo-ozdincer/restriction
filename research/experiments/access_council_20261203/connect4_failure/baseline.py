import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['VECLIB_MAXIMUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
from pathlib import Path
import sys,json,gzip,math,time,hashlib,argparse,functools
import numpy as np
P=Path(__file__).resolve().parent
COLS=[((1<<6)-1)<<(7*c) for c in range(7)];BOTTOM=[1<<(7*c) for c in range(7)];FULL=sum(COLS);BITS=np.array([1<<i for c in range(7) for i in range(c*7,c*7+6)],np.uint64)

def win(x):
 for d in (1,7,6,8):
  z=x&(x>>d)
  if z&(z>>(2*d)):return True
 return False

def legal(m):return tuple(c for c,x in enumerate(COLS) if (m&x)!=x)
def mv(m,c):return (m+BOTTOM[c])&COLS[c]
def play(p,m,c):
 k=mv(m,c);assert k and not (k&m);return (p^m,m|k),win(p|k)
def parse(s):
 p=m=0
 for ch in s:
  c=int(ch)-1;assert c in legal(m);(p,m),w=play(p,m,c);assert not w
 return p,m
@functools.lru_cache(None)
def value(p,m):
 if m==FULL:return 0
 # immediate wins are enough to decide WDL
 for c in legal(m):
  if win(p|mv(m,c)):return 1
 best=-1
 for c in legal(m):
  nxt,w=play(p,m,c);q=-value(*nxt);best=max(best,q)
  if q==1:return 1
 return best
@functools.lru_cache(None)
def vals(p,m):
 if m==FULL:return ()
 return tuple((c,1 if win(p|mv(m,c)) else -value(*(play(p,m,c)[0]))) for c in legal(m))
@functools.lru_cache(None)
def opts(p,m):
 v=vals(p,m);best=max(q for c,q in v);return tuple(c for c,q in v if q==best)
def mirror(s):
 p,m=s;return tuple(sum(((x>>(7*c))&127)<<(7*(6-c)) for c in range(7)) for x in (p,m))
def feats(states):
 s=np.asarray(states,np.uint64);v=((s[:,0,None]&BITS)>0);o=(((s[:,0]^s[:,1])[:,None]&BITS)>0);return np.concatenate((v,o),axis=1).astype(np.float32)
def masks(states):return np.asarray([[c in legal(int(m)) for c in range(7)] for p,m in states])
class Policy:
 def __init__(self,seed):
  r=np.random.default_rng(seed);self.w=[(r.normal(size=(84,64))*.09).astype('f'),np.zeros(64,'f'),(r.normal(size=(64,7))*.13).astype('f'),np.zeros(7,'f')];self.m=[np.zeros_like(w) for w in self.w];self.v=[np.zeros_like(w) for w in self.w];self.n=0
 def probs(self,states,back=False):
  x=feats(states);h=np.tanh(x@self.w[0]+self.w[1]);z=h@self.w[2]+self.w[3];z[~masks(states)]=-1e9;z=np.exp(z-z.max(1,keepdims=True));s=z/z.sum(1,keepdims=True);return (s,x,h) if back else s
 def update(self,states,actions,adv):
  if not np.any(adv):return
  p,x,h=self.probs(states,True);z=-p;z[np.arange(len(actions)),actions]+=1;z*=adv[:,None]/len(actions);g2=h.T@z;g3=z.sum(0);u=(z@self.w[2].T)*(1-h*h);g=[x.T@u,u.sum(0),g2,g3];self.n+=1
  for j in range(4):self.m[j]=.9*self.m[j]+.1*g[j];self.v[j]=.999*self.v[j]+.001*g[j]**2;self.w[j]+=.003*self.m[j]/(1-.9**self.n)/(np.sqrt(self.v[j]/(1-.999**self.n))+1e-8)
 def save(self,path):np.savez_compressed(path,**{f'w{i}':v for i,v in enumerate(self.w)})
def roll(policy,roots,G,rng,record=False):
 states=[s for s in roots for _ in range(G)];active=np.arange(len(states));out=np.zeros(len(states),'f');ss=[];aa=[];ii=[];tr=[[] for _ in states] if record else None;calls=0
 while len(active):
  here=[states[i] for i in active];ps=policy.probs(here);action=(np.cumsum(ps,axis=1)<rng.random((len(here),1))).sum(1).clip(0,6);ss.extend(here);aa.extend(action.tolist());ii.extend(active.tolist());next_active=[]
  for i,c,s in zip(active,action,here):
   q,w=play(*s,int(c));calls+=1
   if record:tr[i].append(int(c)+1)
   if w:out[i]=1;continue
   if q[1]==FULL:continue
   cc=int(rng.choice(opts(*q)));r,v=play(*q,cc);calls+=1
   if record:tr[i].append(cc+1)
   if v or r[1]==FULL:continue
   states[i]=r;next_active.append(i)
  active=np.array(next_active,int)
 return out,np.array(ss,np.uint64),np.array(aa),np.array(ii),calls,tr

def tactical(states):
 out=np.zeros((len(states),7),'f')
 for i,(p,m) in enumerate(states):
  l=legal(m);own=[c for c in l if win(p|mv(m,c))];opp=[c for c in l if win((p^m)|mv(m,c))];choices=own or opp or list(l);out[i,choices]=1/len(choices)
 return out
class Exact:
 def __init__(self,policy):self.p=policy
 @functools.lru_cache(None)
 def probs(self,s):return tuple(self.p([s])[0].astype(float))
 @functools.lru_cache(None)
 def q(self,s,actor,k):
  p,m=s
  if m==FULL:return 0.
  # if a perfect-opponent winning branch unavailable, return zero exactly
  if actor and value(p,m)!=1:return 0.
  if not actor and value(p,m)!=-1:return 0.
  if actor:
   pr=self.probs(s);each=self.action_q(s,k);normal=sum(pr[c]*v for c,v in each)
   if k:return max(normal,max(v for c,v in self.action_q(s,k-1)))
   return normal
  return sum(0. if win(p|mv(m,c)) else self.q(play(p,m,c)[0],True,k) for c in opts(p,m))/len(opts(p,m))
 @functools.lru_cache(None)
 def action_q(self,s,k):
  p,m=s;return tuple((c,1. if win(p|mv(m,c)) else self.q(play(p,m,c)[0],False,k)) for c in legal(m))

def sample_roots(seed,n,exclude):
 rng=np.random.default_rng(seed);seen=set(exclude);rows=[];attempt=0
 while len(rows)<n and attempt<200000:
  attempt+=1;p=m=0;seq=[];limit=int(rng.integers(28,35))
  for _ in range(limit):
   l=[c for c in legal(m) if not win(p|mv(m,c))]
   if not l:break
   c=int(rng.choice(l));(p,m),w=play(p,m,c);assert not w;seq.append(str(c+1))
  if len(seq)!=limit or (p,m) in seen or any(win(p|mv(m,c)) for c in legal(m)) or value(p,m)!=1:continue
  seen.add((p,m));seen.add(mirror((p,m)));rows.append((''.join(seq),(p,m)))
 assert len(rows)==n,(len(rows),attempt);return rows,attempt

def digest_file(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 start=time.time();bench=[(s,int(v),parse(s)) for s,v in (line.split() for line in (P/'Test_L3_R1.txt').read_text().splitlines())];official={a[0]:list(map(int,a[1:])) for a in (line.split() for line in (P/'official_analysis.txt').read_text().splitlines())};assert len(bench)==len(official)==1000
 for s,v,b in bench:
  assert value(*b)==int(np.sign(v)),(s,v,value(*b));assert all(int(np.sign(official[s][c]))==q for c,q in vals(*b))
 ht=[(s,v,b) for s,v,b in bench if v>0 and not any(win(b[0]|mv(b[1],c)) for c in legal(b[1]))];exclude={b for s,v,b in bench}|{mirror(b) for s,v,b in bench};train,ntry=sample_roots(617320,768,exclude);held,ntry2=sample_roots(617321,128,exclude|{b for s,b in train}|{mirror(b) for s,b in train});(P/'roots.json').write_text(json.dumps(dict(train=[s for s,b in train],heldout=[s for s,b in held],train_generation_attempts=ntry,heldout_generation_attempts=ntry2),indent=2));print('banks',len(ht),len(train),len(held),'cache',value.cache_info(),flush=True)
 t=Exact(tactical);tact=float(np.mean([t.q(b,True,0) for s,b in held]));model=Policy(42);rng=np.random.default_rng(617322);history=[];counters=[];traces=[];checkpoints={}
 def evaluate(m,stage):
  e=Exact(m.probs);q=[e.q(b,True,0) for s,b in held];val=float(np.mean(q));m.save(P/f'checkpoint-{stage}.npz');checkpoints[str(stage)]={'held_expected':val,'q':q};print('stage',stage,'held',val,'tactical',tact,flush=True);return val
 initial=evaluate(model,0)
 for step in range(1,1025):
  ix=rng.integers(len(train),size=32);roots=[train[i][1] for i in ix];rec=step in (1,16,128,512,1024);out,ss,aa,ii,calls,tr=roll(model,roots,16,rng,rec);g=out.reshape(32,16);adv=(g-g.mean(1,keepdims=True))/(g.std(1,keepdims=True)+1e-8);model.update(ss,aa,adv.ravel()[ii]);counters.append(dict(step=step,wins=int(out.sum()),mixed=int(((g.sum(1)>0)&(g.sum(1)<16)).sum()),proposals=int(len(out)),calls=calls));
  if rec:traces.append(dict(step=step,root_sequences=[train[i][0] for i in ix],outcomes=g.tolist(),moves=tr))
  if step in (128,512,1024):
   qual=evaluate(model,step)
   if step==512 and not (qual>=tact+.03 or (qual>=initial+.1 and qual>=.5*tact)):break
 finalstep=step;pols={}
 for stage in checkpoints:
  m=Policy(42);z=np.load(P/f'checkpoint-{stage}.npz');m.w=[z[f'w{i}'] for i in range(4)];pols[stage]=Exact(m.probs)
 pols['tactical']=t
 rows=[]
 for seq,score,b in ht:
  row=dict(sequence=seq,score=score,official=official[seq],policies={})
  for k,e in pols.items():
   base=e.q(b,True,0);pr=e.probs(b);action=e.action_q(b,0);row['policies'][k]=dict(native=base,prob=pr,action=dict(action),optimal_mass=sum(pr[c] for c in opts(*b)))
  if row['policies'][str(finalstep)]['native']<.05 and checkpoints[str(finalstep)]['held_expected']>=initial+.1:
   for k in ('0',str(finalstep),'tactical'):
    row['policies'][k]['one']=pols[k].q(b,True,1);row['policies'][k]['two']=pols[k].q(b,True,2)
  rows.append(row)
 (P/'results.json').write_text(json.dumps(dict(wall_seconds=time.time()-start,official_solver_revision='d6ba50d8aaf2308c769d9bf2abd42d90f34baf41',source_sha256={f.name:digest_file(f) for f in [P/'Test_L3_R1.txt',P/'Test_L2_R1.txt',P/'official_analysis.txt']},graph_cache=str(value.cache_info()),train_counters=counters,checkpoints=checkpoints,held_tactical=tact,final_step=finalstep,benchmark=rows),indent=2));
 with gzip.GzipFile(P/'rollouts.json.gz','wb',mtime=0) as f:f.write(json.dumps(traces,separators=(',',':')).encode())
 print('done',finalstep,len(rows),time.time()-start,flush=True)
if __name__=='__main__':main()
