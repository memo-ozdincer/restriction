import argparse, hashlib,json,time,math
from pathlib import Path
import numpy as np
from environment import prufer_to_edges, independence_polynomial, violations, score, tree_id
MODES=('fixed','noise30')
def init(n,seed,H=16):
 r=np.random.default_rng(seed)
 return {'self':r.normal(0,.3/np.sqrt(H),(H,H)).astype('f'),'prev':r.normal(0,.25,(n+1,H)).astype('f'),'cnt':r.normal(0,.2/np.sqrt(n),(n,H)).astype('f'),'pos':r.normal(0,.2,H).astype('f'),'b':np.zeros(H,'f'),'out':r.normal(0,.3/np.sqrt(H),(H,n)).astype('f'),'ob':np.zeros(n,'f')}
def sample(w,n,B,ar,pr,noise=False,cache=False,greedy=False,forced=None):
 L=n-2; H=len(w['b']);h=np.zeros((B,H),'f');prev=np.full(B,n,int);counts=np.zeros((B,n),'f');codes=np.zeros((B,L),int);rec=[];rows=np.arange(B)
 for pos in range(L):
  ppos=pos/max(1,L-1);cx=counts/L;bx=w['prev'][prev]+cx@w['cnt']+ppos*w['pos']+w['b'];sr=[]
  for _ in range(2):
   old=h;z=np.tanh(h@w['self']+bx);eps=pr.standard_normal(h.shape,dtype='f')*.3
   h=z+eps if noise else z
   if cache:sr.append((old,z))
  z=h@w['out']+w['ob'];p=np.exp(z-z.max(1,keepdims=True));p/=p.sum(1,keepdims=True);u=ar.random(B)
  q=forced[:,pos] if forced is not None else p.argmax(1) if greedy else (u[:,None]>np.cumsum(p,1)).sum(1).clip(0,n-1)
  if cache:rec.append((prev.copy(),cx.copy(),ppos,sr,h,p,q))
  codes[:,pos]=q;counts[rows,q]+=1;prev=q
 return codes,rec
def grad(w,rec,weight):
 g={k:np.zeros_like(v) for k,v in w.items()};B=len(weight);dh=np.zeros((B,len(w['b'])),'f');row=np.arange(B)
 for prev,cx,pos,sr,h,p,q in reversed(rec):
  dl=p.copy();dl[row,q]-=1;dl*=weight[:,None]
  g['out']+=h.T@dl;g['ob']+=dl.sum(0);dh+=dl@w['out'].T;dbx=np.zeros_like(dh)
  for old,z in reversed(sr):
   raw=dh*(1-z*z);g['self']+=old.T@raw;dh=raw@w['self'].T;dbx+=raw
  np.add.at(g['prev'],prev,dbx);g['cnt']+=cx.T@dbx;g['pos']+=pos*dbx.sum(0);g['b']+=dbx.sum(0)
 return g
def update(w,m,v,g,t,lr=.003):
 norm=math.sqrt(sum(float(np.sum(z*z)) for z in g.values()));sc=min(1,1/max(norm,1e-12))
 for k in w:
  z=g[k]*sc;m[k]=.9*m[k]+.1*z;v[k]=.999*v[k]+.001*z*z;w[k]-=lr*(m[k]/(1-.9**t))/(np.sqrt(v[k]/(1-.999**t))+1e-8)
def digest(*os):
 return hashlib.sha256(b''.join(z.tobytes() for o in os for z in o.values())).hexdigest()
def verify(n,i,c):
 e=prufer_to_edges(c,n);p=independence_polynomial(n,e);return p,int(i in violations(p))
def evaluate(w,a,seed,N,greedy=False):
 ar=np.random.default_rng(seed);pr=np.random.default_rng(seed+30000);rec=[];hits=0;ids={};best=None;support=[];vals=[]
 for j in range(0,N,128):
  c,_=sample(w,a.n,min(128,N-j),ar,pr,greedy=greedy)
  for row in c:
   p,y=verify(a.n,a.index,row);v=score(p,index=a.index,mode=a.score);h=tree_id(a.n,prufer_to_edges(row,a.n));ids[h]=ids.get(h,0)+1;hits+=y;vals.append(float(v));support.append(max(i for i,k in enumerate(p) if k))
   if best is None or float(v)>best['score']:best=dict(score=float(v),code=row.tolist(),coeff=[str(k) for k in p],hits=y)
   if y and len(rec)<128:rec.append(dict(code=row.tolist(),coeff=[str(k) for k in p],id=h))
 return dict(n=N,hits=hits,unique=len(ids),largest_family=max(ids.values()),mean_score=float(np.mean(vals)),mean_support=float(np.mean(support)),best=best,witnesses=rec)
def run(a):
 start=time.time();w=init(a.n,a.seed);m={k:np.zeros_like(v) for k,v in w.items()};v={k:np.zeros_like(z) for k,z in w.items()};ar=np.random.default_rng(a.seed+20000);pr=np.random.default_rng(a.seed+30000);history=[];witnesses={};best=None;updates=0;fork='';counts=dict(prefix_hits=0,suffix_hits=0,prefix_nonzero=0,suffix_nonzero=0,mixed=0,calls=0);B=a.batch
 for t in range(1,a.updates+1):
  part='prefix' if t<=a.prefix else 'suffix';c,rec=sample(w,a.n,B,ar,pr,a.mode=='noise30' and t>a.prefix,True);vals=[];hits=[]
  for row in c:
   p,y=verify(a.n,a.index,row);q=score(p,index=a.index,mode=a.score);vals.append(q);hits.append(y)
   if best is None or q>best[0]:best=(q,row.tolist(),[str(k) for k in p],y)
   if y:
    k=tree_id(a.n,prufer_to_edges(row,a.n))
    if len(witnesses)<128:witnesses[k]=dict(code=row.tolist(),coeff=[str(z) for z in p],first_call=counts['calls']+len(vals))
  counts['calls']+=B;counts[part+'_hits']+=sum(hits);counts['mixed']+=int(0<sum(hits)<B)
  if any(q!=vals[0] for q in vals):
   r=np.asarray(vals,'d');sd=r.std()
   if sd and np.isfinite(sd):
    adv=((r-r.mean())/(sd*B)).astype('f');g=grad(w,rec,adv);updates+=1;update(w,m,v,g,updates);counts[part+'_nonzero']+=1
  if t==a.prefix:fork=digest(w,m,v);prefix_eval=evaluate(w,a,92811,1024)
  if t%128==0:history.append(dict(step=t,counts=dict(counts),best=float(best[0])))
 final=evaluate(w,a,92822,4096);greedy=evaluate(w,a,92833,1,True)
 out=dict(config=vars(a),fork=fork,counts=counts,history=history,best=dict(score=float(best[0]),code=best[1],coeff=best[2],hits=best[3]),witnesses=witnesses,prefix_eval=prefix_eval,final_eval=final,greedy=greedy,weight_hash=digest(w),weights={k:z.tolist() for k,z in w.items()},seconds=time.time()-start)
 Path(a.out).write_text(json.dumps(out,indent=2)+'\n');print(a.n,a.score,a.seed,a.mode,counts,final['hits'],final['best']['score'],flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--n',type=int,required=True);p.add_argument('--index',type=int,required=True);p.add_argument('--score',choices=['raw','normalized','binary'],required=True);p.add_argument('--seed',type=int,required=True);p.add_argument('--mode',choices=MODES,required=True);p.add_argument('--updates',type=int,default=1024);p.add_argument('--prefix',type=int,default=512);p.add_argument('--batch',type=int,default=128);p.add_argument('--out',required=True);run(p.parse_args())
