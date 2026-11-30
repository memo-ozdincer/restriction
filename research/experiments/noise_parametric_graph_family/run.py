import argparse,hashlib,json,time,math
from pathlib import Path
import numpy as np
from verifier import audit,inputs
H=16
def init(seed):
 r=np.random.default_rng(seed)
 return {'self':r.normal(0,.3/np.sqrt(H),(H,H)).astype('f'),'near':r.normal(0,.3/np.sqrt(H),(H,H)).astype('f'),'obs':r.normal(0,.4,(2,H)).astype('f'),'b':np.zeros(H,'f'),'out':r.normal(0,.3/np.sqrt(H),H).astype('f'),'ob':np.zeros(1,'f')}
def structure(n):
 i,j=inputs(n);x=np.stack([i/(n-1),j/(n-1)],1).astype('f')
 # Symmetric linear sum over complete undirected incident edges, excluding self.
 return x,i,j
def aggregate(h,i,j,n):
 s=np.zeros((n,h.shape[0],h.shape[-1]),'f');z=h.transpose(1,0,2)
 np.add.at(s,i,z);np.add.at(s,j,z)
 return ((s[i]+s[j]).transpose(1,0,2)-2*h)/(2*(n-2))
def forward(w,n,B,T,pr=None,noise=False,cache=False):
 x,i,j=structure(n);bx=x@w['obs']+w['b'];h=np.zeros((B,len(i),H),'f');hist=[]
 for t in range(T):
  prev=h;near=aggregate(h,i,j,n);z=np.tanh(prev@w['self']+near@w['near']+bx);eps=pr.standard_normal(h.shape,dtype='f')*.3 if pr is not None else None;h=z+eps if noise else z
  if cache:hist.append((prev,near,z))
 q=h@w['out']+w['ob'][0];p=np.exp(-np.logaddexp(0,-q));return p,(hist,x,h,i,j,n)
def grad(w,ca,dl):
 hist,x,h,i,j,n=ca;g={k:np.zeros_like(v) for k,v in w.items()};g['out']=h.reshape(-1,H).T@dl.ravel();g['ob'][0]=dl.sum();dh=dl[:,:,None]*w['out']
 for prev,near,z in reversed(hist):
  raw=dh*(1-z*z);f=raw.reshape(-1,H);g['self']+=prev.reshape(-1,H).T@f;g['near']+=near.reshape(-1,H).T@f;g['obs']+=x.T@raw.sum(0);g['b']+=f.sum(0);dh=raw@w['self'].T+aggregate(raw@w['near'].T,i,j,n)
 return g
def update(w,m,v,g,t):
 norm=math.sqrt(sum(float(np.sum(z*z)) for z in g.values()));sc=min(1,1/max(norm,1e-12))
 for k in w:
  z=g[k]*sc;m[k]=.9*m[k]+.1*z;v[k]=.999*v[k]+.001*z*z;w[k]-=.003*(m[k]/(1-.9**t))/(np.sqrt(v[k]/(1-.999**t))+1e-8)
def digest(*os):return hashlib.sha256(b''.join(z.tobytes() for o in os for z in o.values())).hexdigest()
def eval(w):
 E={}
 for n in (5,10,15,20,25,30,40,55):
  x,i,j=structure(n);u=np.random.default_rng(900345+n).random((256,len(x)));Z={}
  for T in (6,12,24):
   p,_=forward(w,n,1,T);p=p[0];samples=u<p;hits=[int(audit(n,e)) for e in samples];g=p>.5;Z[str(T)]=dict(n=256,hits=sum(hits),greedy=int(audit(n,g)),greedy_edges=np.flatnonzero(g).tolist(),success_examples=[np.flatnonzero(e).tolist() for e,h in zip(samples,hits) if h][:8],prob_sha256=hashlib.sha256(p.tobytes()).hexdigest())
  E[str(n)]=Z
 return E
def run(a):
 start=time.time();w=init(a.seed);m={k:np.zeros_like(v) for k,v in w.items()};v={k:np.zeros_like(z) for k,z in w.items()};ar=np.random.default_rng(a.seed+20000);pr=np.random.default_rng(a.seed+30000);counts={str(n):dict(hits=0,attempts=0,mixed=0,node_ticks=0) for n in (5,10,15)};updates=0
 for t in range(1,3001):
  n=5 if t<=1800 or a.regimen=='small' else (5,10,15)[(t-1801)%3];B=128;p,ca=forward(w,n,B,6,pr,a.mode=='noise30' and t>1800,True);q=ar.random(p.shape)<p;rw=np.array([audit(n,e) for e in q],'f');z=counts[str(n)];z['hits']+=int(rw.sum());z['attempts']+=B;z['node_ticks']+=2*B*p.shape[1]*6
  if 0<rw.sum()<B:
   z['mixed']+=1;adv=(rw-rw.mean())/B;g=grad(w,ca,(p-q)*adv[:,None]);updates+=1;update(w,m,v,g,updates)
  if t==1800:fork=digest(w,m,v);prefix_counts=json.loads(json.dumps(counts));prefix=eval(w)
 E=eval(w);out=dict(config=vars(a),fork=fork,counts=counts,prefix_counts=prefix_counts,prefix_eval=prefix,eval=E,weights={k:z.tolist() for k,z in w.items()},parameters=sum(z.size for z in w.values()),seconds=time.time()-start)
 Path(a.out).write_text(json.dumps(out,indent=2)+'\n');print(a.regimen,a.mode,a.seed,counts,{n:z['6']['hits'] for n,z in E.items()},flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--seed',type=int,required=True);p.add_argument('--mode',choices=['fixed','noise30'],required=True);p.add_argument('--regimen',choices=['small','mixed'],required=True);p.add_argument('--out',required=True);run(p.parse_args())
