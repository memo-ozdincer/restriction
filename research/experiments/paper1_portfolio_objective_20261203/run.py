import os,json,hashlib,gzip,time,argparse,itertools,subprocess,math
from pathlib import Path
import numpy as np
import network as net
P=Path(__file__).resolve().parent
B,G,H,STEPS=16,8,100,64;R=B*G
A=np.asarray(list(itertools.permutations(range(8),2)),int);CODES=(8*A[:,0]+A[:,1]).tolist();AI={tuple(a):i for i,a in enumerate(A)}
I=np.eye(8,dtype=np.uint8)
INPUTS=[sum(((x>>k)&1)<<x for x in range(256)) for k in range(8)]
def exact(x,seq):
 wires=[]
 for row in x:
  w=0
  for b,v in zip(row,INPUTS):
   if b:w^=v
  wires.append(w)
 for a in seq:wires[int(a)%8]^=wires[int(a)//8]
 return wires==INPUTS
class Compiler:
 def __init__(self):
  t=time.monotonic();self.p=subprocess.Popen([str(P/'compiler'),'--retime-server'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
  assert self.p.stdout.readline().strip()=='READY';self.startup=time.monotonic()-t;self.calls=0;self.probes=0;self.wall=0
 def comp(self,x,seq,seed):
  t=time.monotonic();assert exact(x,seq)
  self.p.stdin.write(' '.join(map(str,[8,seed,len(seq),*seq]))+'\n');self.p.stdin.flush();z=json.loads(self.p.stdout.readline());out=z['seq'];assert exact(x,out);assert len(out)<=len(seq)
  self.calls+=1;self.probes+=z['probes'];self.wall+=time.monotonic()-t;return out
 def close(self):
  self.p.stdin.close();assert self.p.wait()==0
def digest(w):return hashlib.sha256(b''.join(w[k].tobytes() for k in sorted(w))).hexdigest()
def inv(x):
 z=x.copy();t=I.copy()
 for i in range(8):
  j=i+np.flatnonzero(z[i:,i])[0];z[[i,j]]=z[[j,i]];t[[i,j]]=t[[j,i]]
  for j in range(8):
   if j!=i and z[j,i]:z[j]^=z[i];t[j]^=t[i]
 assert np.array_equal(z,I);return t
def orient(x,k,p):
 z=x if k==0 else inv(x) if k==1 else x.T if k==2 else inv(x).T
 q=np.argsort(p);return z[np.ix_(q,q)]
def back(seq,k,p):
 q=np.argsort(p);z=[(int(q[A[a,0]]),int(q[A[a,1]])) for a in seq]
 if k in (1,2):z=z[::-1]
 if k in (2,3):z=[(j,i) for i,j in z]
 return [8*c+t for c,t in z]
def rollout(w,roots,uniform=None):
 N=len(roots);cur=roots.copy();done=np.all(cur==I,axis=(1,2));states=np.empty((N,H,8,8),np.uint8);acts=np.full((N,H),-1,np.int8);probs=np.zeros((N,H),np.float32);length=np.zeros(N,np.int16);seen=None if uniform is not None else [set() for _ in roots];stop=done.copy();calls=0
 for t in range(H):
  ii=np.flatnonzero(~stop)
  if seen is not None:
   keep=[]
   for j in ii:
    key=cur[j].tobytes()
    if key in seen[j]:stop[j]=True
    else:seen[j].add(key);keep.append(j)
   ii=np.asarray(keep,dtype=int)
  if not len(ii):break
  x=cur[ii].reshape(-1,64).astype(np.float32);z=net.logits(w,x);p=net.prob(z);calls+=len(ii)
  if uniform is not None:
   cum=p.cumsum(1);cum[:,-1]=1;a=(uniform[t,ii,None]>cum).sum(1)
  else:a=z.argmax(1)
  assert (a<56).all();states[ii,t]=cur[ii];acts[ii,t]=a;probs[ii,t]=p[np.arange(len(ii)),a];length[ii]+=1
  c,d=A[a].T;cur[ii,d]^=cur[ii,c]
  hit=np.all(cur[ii]==I,axis=(1,2));done[ii[hit]]=True;stop[ii[hit]]=True
 return states,acts,probs,length,done,calls
def evaluate(w,data,co):
 mats=data['test'];frames=list(zip(data['frame_k'],data['frame_p']));out={}
 # independently run each budget (not an amortized hypothetical timing)
 for K in (1,4,8,50):
  t=time.monotonic();roots=np.stack([orient(x,k,p) for x in mats for k,p in frames[:K]])
  _,acts,_,length,done,calls=rollout(w,roots);raw=[];comp=[];paths=[]
  for j,x in enumerate(mats):
   rr=[];cc=[];rows=[]
   for f,(k,p) in enumerate(frames[:K]):
    i=j*K+f
    if not done[i]:rr.append(100);cc.append(100);rows.append(dict(status='failed',raw_len=int(length[i]),raw=back(acts[i,:length[i]],k,p)));continue
    seq=back(acts[i,:length[i]],k,p);ans=co.comp(x,seq,41817+j*50+f);rr.append(len(seq));cc.append(len(ans));rows.append(dict(status='valid',raw=seq,compiled=ans))
   raw.append(rr);comp.append(cc);paths.append(rows)
  r=np.asarray(raw);c=np.asarray(comp);ri=r.argmin(1);ca=c.min(1);rv=c[np.arange(len(c)),ri]
  out[str(K)]=dict(wall=time.monotonic()-t,calls=calls,solved=int((ca<100).sum()),raw_best=r.min(1).tolist(),compiled_best=ca.tolist(),raw_winner_compiled=rv.tolist(),rank_reversals=int((rv>ca).sum()),candidates=paths)
  print('eval',K,'raw',r.min(1).mean(),'compiled',ca.mean(),'reversals',int((rv>ca).sum()),'wall',out[str(K)]['wall'],flush=True)
 return out
def main():
 a=argparse.ArgumentParser();a.add_argument('mode',choices=['mean_loo','max_loo','compiled','frozen']);a.add_argument('--out',type=Path,required=True);a.add_argument('--lr-scale',type=float,default=1);args=a.parse_args();net.LR*=args.lr_scale
 out=args.out;out.mkdir(exist_ok=True,parents=True);w={k:v.copy() for k,v in np.load(P/'weights.npz').items()};data=dict(np.load(P/'data.npz'));initial=digest(w);co=Compiler();t0=time.monotonic();history=[];allraw=[];uniformhash=hashlib.sha256();m={k:np.zeros_like(v) for k,v in w.items()};v={k:np.zeros_like(v) for k,v in w.items()};opt=0
 if args.mode!='frozen':
  for t,root in enumerate(data['train']):
   uniform=np.random.default_rng(389100+t).random((H,R));uniformhash.update(uniform.tobytes())
   roots=np.repeat(root,G,axis=0);states,acts,probs,length,done,calls=rollout(w,roots,uniform)
   raw=np.where(done,-length,-101).astype(float);compiled=raw.copy();seqs=[]
   for i in range(R):
    seq=[CODES[a] for a in acts[i,:length[i]]]
    if done[i]:
     z=co.comp(roots[i],seq,41817+t*R+i);compiled[i]=-len(z)
    else:z=None;assert not exact(roots[i],seq)
    seqs.append(dict(raw=seq,compiled=z))
   rr=raw.reshape(B,G);cc=compiled.reshape(B,G);std=cc.std(1,keepdims=True)
   if args.mode=='mean_loo':adv=cc-(cc.sum(1,keepdims=True)-cc)/(G-1)
   elif args.mode=='max_loo':
    leave=np.stack([np.max(np.delete(cc,i,axis=1),axis=1) for i in range(G)],axis=1)
    adv=cc.max(1,keepdims=True)-leave
   else:adv=(cc-cc.mean(1,keepdims=True))/(std+1e-8)
   adv=adv.astype(np.float32).ravel();valid=acts>=0;use=valid&(adv[:,None]!=0);ss=states[use].reshape(-1,64).astype(np.float32);ac=acts[use];ww=np.broadcast_to(adv[:,None],acts.shape)[use];back=0
   if len(ss):
    grads={k:np.zeros_like(v) for k,v in w.items()}
    for j in range(0,len(ss),1024):
     x=ss[j:j+1024];aa=ac[j:j+1024];weights=ww[j:j+1024];p=net.prob(net.logits(w,x)).astype(np.float32);p[np.arange(len(aa)),aa]-=1;p*=weights[:,None]/R
     for k,g in net.backward(w,x,p).items():grads[k]+=g
    opt+=1;net.adam(w,grads,m,v,opt);back=len(ss)
   ri=rr.argmax(1);cv=cc[np.arange(B),ri];best=cc.max(1);flip=cv<best
   history.append(dict(t=t,solved=int(done.sum()),raw_mean=float(-raw.mean()),compiled_mean=float(-compiled.mean()),calls=calls,backward=back,mixed=int((std>0).sum()),rank_flips=int(flip.sum()),raw_best_compiled=(-cv).tolist(),compiled_best=(-best).tolist(),root_raw=(-rr).tolist(),root_compiled=(-cc).tolist(),seconds=time.monotonic()-t0))
   allraw.append(dict(t=t,seqs=seqs,raw=raw.tolist(),compiled=compiled.tolist(),advantages=adv.tolist()))
   if (t+1)%8==0:print(args.mode,t+1,history[-1],flush=True)
  with gzip.GzipFile(out/'train_raw.json.gz','wb',mtime=0) as f:f.write(json.dumps(allraw,separators=(',',':')).encode())
 trainwall=time.monotonic()-t0;ct=dict(calls=co.calls,probes=co.probes,wall=co.wall);np.savez_compressed(out/'final.npz',**w)
 (out/'history.json').write_text(json.dumps(history,indent=2)+'\n');evals=evaluate(w,data,co);co.close()
 result=dict(mode=args.mode,lr_scale=args.lr_scale,initial=initial,final=digest(w),physical_proposals=STEPS*R if args.mode!='frozen' else 0,uniform_sha=uniformhash.hexdigest(),trainwall=trainwall,startup=co.startup,train_compiler=ct,total_compiler=dict(calls=co.calls,probes=co.probes,wall=co.wall),updates=opt,eval=evals)
 with gzip.GzipFile(out/'report.json.gz','wb',mtime=0) as f:f.write(json.dumps(result,separators=(',',':')).encode())
if __name__=='__main__':main()
