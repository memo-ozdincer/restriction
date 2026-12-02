import argparse,copy,hashlib,json,math,time
from pathlib import Path
import numpy as np
import baseline as b,fork as f,named as n,regularizers as reg
MODES=('fixed','noise30','rademacher','quant25','quant50','bottleneck','horizon','jacobian','consistency')
def forward(w,x,ch,T,mode='fixed',eps=None,cache=False):
 B,N,_=x.shape;H=len(w['bias']);h=np.zeros((B,N,H),'f');bx=x@w['obs']+w['bias'];idx=np.flatnonzero(ch[:,0]>=0);a,c=ch[idx].T;hist=[];mask=np.arange(H)<H//2
 for t in range(T):
  prev=h;l=np.zeros_like(h);r=np.zeros_like(h);l[:,idx]=h[:,a];r[:,idx]=h[:,c]
  if 'right'in w:z=np.tanh(prev@w['self']+l@w['left']+r@w['right']+bx)
  else:l+=r;z=np.tanh(prev@w['self']+l@w['left']+bx)
  if cache:hist.append((prev,l,r,z))
  if mode=='noise30':h=z+.3*eps[t]
  elif mode=='rademacher':h=z+.3*np.where(eps[t]>=0,1.,-1.).astype('f')
  elif mode.startswith('quant'):q=.25 if mode=='quant25' else .5;h=np.round(z/q)*q
  elif mode=='bottleneck':h=z*mask
  else:h=z
 logits=h[:,0]@w['out']+w['ob'];p=np.exp(logits-logits.max(1,keepdims=True));p/=p.sum(1,keepdims=True)
 return p,(hist,x,h[:,0],idx,a,c)
def grad(w,ca,dl,mode):
 if mode!='bottleneck':return b.grad(w,ca,dl)
 hist,x,last,idx,a,c=ca;H=len(w['bias']);g={k:np.zeros_like(v) for k,v in w.items()};g['out']=last.T@dl;g['ob']=dl.sum(0);dh=np.zeros((len(x),x.shape[1],H),'f');dh[:,0]=dl@w['out'].T;mask=np.arange(H)<H//2
 for prev,l,r,z in reversed(hist):
  raw=dh*mask*(1-z*z);g0=raw.reshape(-1,H);g['self']+=prev.reshape(-1,H).T@g0;g['left']+=l.reshape(-1,H).T@g0;g['obs']+=x.reshape(-1,x.shape[-1]).T@g0;g['bias']+=g0.sum(0)
  dh=raw@w['self'].T;q=raw[:,idx]@w['left'].T;dh[:,a]+=q
  if 'right'in w:g['right']+=r.reshape(-1,H).T@g0;dh[:,c]+=raw[:,idx]@w['right'].T
  else:dh[:,c]+=q
 return g
def make(tab,d,tr,i):
 D=int(tr.integers(1,min(3,1+(i-1)//300)+1));ch=b.tree(D=D);x,y=b.tasks(tab,tr,24,ch) if tab is not None else n.tasks(d,tr,24,ch);return ch,x,y
def train(tab,d,state,start,end,mode,lam=0.,cal=False):
 w,m,v,rng=state;tr,ar,pr,hr=rng;H=len(w['bias']);cnt=dict(attempts=0,wins=0,mixed=0,forward_node_ticks=0,backward_node_ticks=0,aux_forward=0,aux_backward=0);inputs=hashlib.sha256();draws=hashlib.sha256();norms=[];aux=[]
 for i in range(start,end+1):
  ch,x,y=make(tab,d,tr,i);inputs.update(ch.tobytes()+x.tobytes()+y.tobytes());x=np.repeat(x,8,0);y=np.repeat(y,8);B=len(y)
  eps=pr.standard_normal((6,B,len(ch),H),dtype='f');u=ar.random(B);draws.update(eps.tobytes()+u.tobytes())
  # Separate RNG independent of common task/action/noise streams.
  perm=np.argsort(hr.random((B//8,8)),axis=1);short=np.sort((np.arange(B//8)[:,None]*8+perm[:,:4]).ravel());long=np.setdiff1d(np.arange(B),short)
  if mode=='horizon':
   p=np.zeros((B,len(w['ob'])),'f');parts=[]
   for ix,T in ((short,4),(long,8)):
    a,ca=forward(w,x[ix],ch,T,cache=True);p[ix]=a;parts.append((ix,ca))
  else:
   p,ca=forward(w,x,ch,6,mode,eps,True);parts=[(np.arange(B),ca)]
  ac=(u[:,None]>np.cumsum(p,1)).sum(1).clip(0,p.shape[1]-1);r=(ac==y).astype('f').reshape(-1,8);adv=(r-r.mean(1,keepdims=True)).ravel();dl=p.copy();dl[np.arange(B),ac]-=1;dl*=adv[:,None]/B
  g={k:np.zeros_like(v) for k,v in w.items()}
  for ix,ca in parts:
   a=grad(w,ca,dl[ix],mode)
   for k in g:g[k]+=a[k]
  if mode in ('jacobian','consistency'):
   a,l,fc,bc=reg.reg_grad(w,ca,eps,mode);cnt['aux_forward']+=fc;cnt['aux_backward']+=bc;norms.append(reg.norm(g));aux.append(reg.norm(a))
   for k in g:g[k]+=lam*a[k]
  if not cal:b.step(w,m,v,g,i)
  cnt['wins']+=int(r.sum());cnt['attempts']+=B;cnt['mixed']+=int(((r.sum(1)>0)&(r.sum(1)<8)).sum());cnt['forward_node_ticks']+=6*B*len(ch);cnt['backward_node_ticks']+=6*B*len(ch)
 cnt.update(task_sha256=inputs.hexdigest(),draw_sha256=draws.hexdigest())
 if cal:cnt.update(mean_rl=float(np.mean(norms)),mean_aux=float(np.mean(aux)))
 return cnt
def named_eval(d,w,mode='fixed'):
 rng=np.random.default_rng(740222);out={};H=len(w['bias'])
 for kind,size,num in [('full',3,128),('full',8,64),('irregular',256,64),('dag',32,64)]:
  pp=[];yy=[];epp=[];g=allg=0;ng=0
  for _ in range(num if kind in ('irregular','dag') else 1):
   ch=n.tree(depth=size) if kind=='full' else n.tree(leaves=size,rng=rng) if kind=='irregular' else b.dag(rng,size);D=b.depth(ch)
   if kind=='dag':
    # Independent natural random graph leaves and operator tags, exact oracle.
    C,K,_=n.DOMAINS[d];lf=ch[:,0]<0;v=rng.integers(C,size=(1,len(ch)));ks=rng.integers(K,size=(1,len(ch)));x=np.zeros((1,len(ch),C+K),'f');x[:,lf,:C]=np.eye(C)[v[:,lf]];x[:,~lf,C:]=np.eye(K)[ks[:,~lf]];y=n.label(d,v,ks,ch)
   else:x,y=n.tasks(d,rng,1 if kind=='irregular' else num,ch)
   # Root output and all internal gate values from actual input.
   C,K,_=n.DOMAINS[d];z=x[:,:,:C].argmax(-1);tags=x[:,:,C:].argmax(-1);idx=np.flatnonzero(ch[:,0]>=0)
   for i in reversed(idx):
    a,c=ch[i];z[:,i]=n.op(d,tags[:,i],z[:,a],z[:,c])
   assert np.array_equal(z[:,0],y);T=6 if kind=='full' and size==3 else 2*(D+1)
   for j in range(0,len(y),8):
    xx=x[j:j+8];yy0=y[j:j+8];hs=np.zeros((*xx.shape[:2],H),'f');bx=xx@w['obs']+w['bias'];a,c=ch[idx].T
    for t in range(1,4*(D+1)+1):
     l=np.zeros_like(hs);l[:,idx]=hs[:,a]+hs[:,c];hs=np.tanh(hs@w['self']+l@w['left']+bx)
     if mode.startswith('quant'):q=.25 if mode=='quant25' else .5;hs=np.round(hs/q)*q
     elif mode=='bottleneck':hs=hs*(np.arange(H)<H//2)
     if t in (T,4*(D+1)):
      logits=hs@w['out']+w['ob']; p=np.exp(logits-logits.max(-1,keepdims=True));p/=p.sum(-1,keepdims=True)
      if t==T:
       pp.extend(p[:,0]);yy.extend(yy0);ok=p[:,idx].argmax(-1)==z[j:j+8,idx];g+=int(ok.sum());ng+=ok.size;allg+=int(ok.all(1).sum())
      if t==4*(D+1):epp.extend(p[:,0])
  p=np.array(pp);q=np.array(epp);y=np.array(yy);out[f'{kind}-{size}']=dict(n=len(y),exact=float(p[np.arange(len(y)),y].mean()),greedy=int((p.argmax(1)==y).sum()),extended=float(q[np.arange(len(y)),y].mean()),gate_accuracy=g/ng,all_gate_exact=allg)
 return out
def main(a):
 start=time.time()
 if a.old:
  old=json.loads(Path(a.old).read_text());assert old['qualified'];tab=np.array(old['table']['operation']);state=f.params(tab,old['seed']);w,m,v,rng=state;ct=f.train(tab,state,1,old['config']['prefix'],False);assert ct==old['prefix_counts'] and b.digest(w,m,v)==old['fork'];assert f.snap(w)==old['prefix_weights'];state=(w,m,v,[*rng,np.random.default_rng(old['seed']+50000)]);seed=old['seed'];si=old['config']['prefix']+1;end=si+old['config']['suffix']-1;fork=old['fork'];d=None
 else:
  tab=None;d=a.domain;seed=a.seed;w=n.init(d,np.random.default_rng(seed),2 if d=='nand' else 16);m={k:np.zeros_like(v) for k,v in w.items()};v={k:np.zeros_like(v) for k,v in w.items()};state=(w,m,v,[np.random.default_rng(seed+i) for i in (10000,20000,30000,50000)]);train(tab,d,state,1,1800,'fixed');fork=b.digest(w,m,v);si=1801;end=3000
 lam=0.
 if a.mode in ('jacobian','consistency'):
  cal=train(tab,d,copy.deepcopy(state),si,si+15,a.mode,0,True);lam=min(100.,max(.01,cal['mean_rl'])/max(cal['mean_aux'],1e-12))
 ct=train(tab,d,state,si,end,a.mode,lam)
 if a.old:
  orig=old['branches']['ordinary']['counts'];assert all(ct[k]==orig[k] for k in ('attempts','forward_node_ticks','backward_node_ticks','task_sha256','draw_sha256'));E=f.eval_all(tab,w);assert all(E[k]['bank_sha256']==old['branches']['ordinary']['eval'][k]['bank_sha256'] for k in E if 'bank_sha256'in E[k]);ret=None
 else:E=named_eval(d,w);ret=named_eval(d,w,a.mode) if a.mode.startswith('quant') or a.mode=='bottleneck' else None
 R=dict(domain=d,seed=seed,mode=a.mode,source=a.old,table=old['table']['id'] if a.old else None,fork=fork,lam=lam,counts=ct,eval=E,retained=ret,weights=f.snap(w),seconds=time.time()-start);Path(a.out).write_text(json.dumps(R,separators=(',',':'))+'\n');print(a.old or d,seed,a.mode,round(E['irregular-256']['registered']['exact'] if a.old else E['irregular-256']['exact'],3),flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--old');p.add_argument('--domain',choices=['nand','rps','minimax','minrps']);p.add_argument('--seed',type=int);p.add_argument('--mode',choices=MODES,required=True);p.add_argument('--out',required=True);main(p.parse_args())
