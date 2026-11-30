"""Frozen checkpoint / ordinary / noise forks, same baseline training implementation."""
import argparse,copy,hashlib,json,math,time
from pathlib import Path
import numpy as np
import baseline as b

def params(tab,seed):
 w=b.init(tab,np.random.default_rng(seed),16);m={k:np.zeros_like(v) for k,v in w.items()};v={k:np.zeros_like(z) for k,z in w.items()};rng=[np.random.default_rng(seed+j) for j in (10000,20000,30000)]
 return w,m,v,rng

def train(tab,state,start,end,noise):
 w,m,v,rng=state;tr,ar,pr=rng;cnt=dict(attempts=0,wins=0,mixed=0,forward_node_ticks=0,backward_node_ticks=0);inputs=hashlib.sha256();draws=hashlib.sha256()
 for i in range(start,end+1):
  D=int(tr.integers(1,min(3,1+(i-1)//300)+1));ch=b.tree(D=D);x,y=b.tasks(tab,tr,24,ch);inputs.update(ch.tobytes()+x.tobytes()+y.tobytes());x=np.repeat(x,8,0);y=np.repeat(y,8);B=len(y)
  eps=pr.standard_normal((6,B,len(ch),16),dtype='f');u=ar.random(B);draws.update(eps.tobytes()+u.tobytes());p,ca=b.forward(w,x,ch,6,.3*eps if noise else None,True)
  ac=(u[:,None]>np.cumsum(p,1)).sum(1).clip(0,p.shape[1]-1);r=(ac==y).astype('f').reshape(-1,8);adv=(r-r.mean(1,keepdims=True)).reshape(-1);dl=p.copy();dl[np.arange(B),ac]-=1;dl*=adv[:,None]/B
  b.step(w,m,v,b.grad(w,ca,dl),i);cnt['wins']+=int(r.sum());cnt['attempts']+=B;cnt['mixed']+=int(((r.sum(1)>0)&(r.sum(1)<8)).sum());cnt['forward_node_ticks']+=6*B*len(ch);cnt['backward_node_ticks']+=6*B*len(ch)
 cnt.update(task_sha256=inputs.hexdigest(),draw_sha256=draws.hexdigest());return cnt

def primitive(tab,w):
 C=len(tab);ch=b.tree(D=1);x=np.zeros((C*C,3,C+1),'f');pairs=np.indices((C,C)).reshape(2,-1).T;x[:,0,C]=1
 for j in (0,1):x[:,j+1,:C]=np.eye(C,dtype='f')[pairs[:,j]]
 p,_=b.forward(w,x,ch,6);y=tab.ravel();g=p.argmax(1)
 return dict(n=len(y),correct=int((g==y).sum()),expected=float(p[np.arange(len(y)),y].mean()),pred=g.reshape(C,C).tolist(),truth=tab.tolist(),p_true=p[np.arange(len(y)),y].reshape(C,C).tolist())

def native(tab,w):
 x,y=b.tasks(tab,np.random.default_rng(81003),256,b.tree(D=3),True);p,_=b.forward(w,x,b.tree(D=3),6)
 return dict(n=len(y),correct=int((p.argmax(1)==y).sum()),exact=float(p[np.arange(len(y)),y].mean()),labels=np.bincount(y,minlength=len(tab)).tolist())

def truth(tab,ch,x,y):
 z=x[:,:,:len(tab)].argmax(-1)
 for i in range(len(ch)-1,-1,-1):
  a,c=ch[i]
  if a>=0:z[:,i]=tab[z[:,a],z[:,c]]
 assert np.array_equal(z[:,0],y)
 return z

def rollout(w,x,ch,y,T,Hr):
 C=len(w['ob']);B,N,_=x.shape;H=len(w['bias']);h=np.zeros((B,N,H),'f');bx=x@w['obs']+w['bias'];idx=np.flatnonzero(ch[:,0]>=0);a,c=ch[idx].T;mask=ch[:,0]>=0
 roots=[];reg=None;end=None;gatehist=[]
 for t in range(1,T+1):
  l=np.zeros_like(h);r=np.zeros_like(h);l[:,idx]=h[:,a];r[:,idx]=h[:,c]
  if 'right' in w:h=np.tanh(h@w['self']+l@w['left']+r@w['right']+bx)
  else:h=np.tanh(h@w['self']+(l+r)@w['left']+bx)
  logits=h@w['out']+w['ob'];g=logits.argmax(-1);ok=g==y;roots.append(ok[:,0]);gatehist.append(int(ok[:,mask].sum()))
  if t in (Hr,T):
   lgt=logits[:,0]-logits[:,0].max(1,keepdims=True);p=np.exp(lgt);p/=p.sum(1,keepdims=True)
   met=dict(n=B,correct=int(ok[:,0].sum()),p_true=p[np.arange(B),y[:,0]].tolist(),root_y=y[:,0].tolist(),root_correct=ok[:,0].tolist(),gate_correct=int(ok[:,mask].sum()),gates=int(B*mask.sum()),all_correct=int(ok[:,mask].all(1).sum()))
   if t==Hr:reg=met
   if t==T:end=met
 a=np.array(roots);ever=a.any(0);first=np.where(ever,a.argmax(0)+1,0);per=np.logical_and.accumulate(a[::-1],axis=0)[::-1];settled=per.any(0);persist=np.where(settled,per.argmax(0)+1,0);relapse=np.any(a[:-1]&~a[1:],axis=0)
 return reg,end,dict(first=first.tolist(),persistent=persist.tolist(),relapse=relapse.tolist(),root_correct_by_tick=a.sum(1).tolist(),gate_correct_by_tick=gatehist),h

def evaluation(tab,w,kind,size,n,seed):
 rng=np.random.default_rng(seed);sha=hashlib.sha256();reg=[];end=[];times=[];states=[];truths=[];cost=0
 # Split regular trees into chunks to bound memory, but preserve identical RNG draws across branches.
 for _ in range(n if kind in ('irregular','dag') else 1):
  ch=b.tree(D=size) if kind=='full' else b.tree(L=size,rng=rng) if kind=='irregular' else b.dag(rng,size)
  D=b.depth(ch);Hr=6 if kind=='full' and size==3 else 2*(D+1);T=max(6,4*(D+1));x,y=b.tasks(tab,rng,1 if kind!='full' else n,ch,True);z=truth(tab,ch,x,y);sha.update(ch.tobytes()+x.tobytes()+y.tobytes())
  for i in range(0,len(y),8):
   m,q,t,h=rollout(w,x[i:i+8],ch,z[i:i+8],T,Hr);reg.append(m);end.append(q);times.append(dict(depth=D,registered=Hr,extended=T,**t));cost+=len(y[i:i+8])*len(ch)*T
   if kind=='dag':states.append(h.reshape(-1,h.shape[-1]));truths.append(z[i:i+8].ravel())
 def agg(a):
  y=np.concatenate([r['root_y'] for r in a]);ok=np.concatenate([r['root_correct'] for r in a]);p=np.concatenate([r['p_true'] for r in a]);C=len(tab)
  return dict(n=len(y),correct=int(ok.sum()),exact=float(p.mean()),class_counts=np.bincount(y,minlength=C).tolist(),class_correct=np.bincount(y,weights=ok,minlength=C).astype(int).tolist(),class_expected_sum=np.bincount(y,weights=p,minlength=C).tolist(),gate_correct=sum(r['gate_correct'] for r in a),gates=sum(r['gates'] for r in a),all_correct=sum(r['all_correct'] for r in a))
 return dict(registered=agg(reg),extended=agg(end),timing=times,bank_sha256=sha.hexdigest(),node_ticks=cost), (np.concatenate(states),np.concatenate(truths)) if states else None

def local(tab,w,pool):
 h,y=pool;C=len(tab);H=len(w['bias']);rng=np.random.default_rng(726221)
 pools=[h[y==i] for i in range(C)];fallback=[]
 for i,p in enumerate(pools):
  if len(p)==0:
   xx=np.zeros((1,1,C+1),'f');xx[0,0,i]=1;hh=np.zeros((1,H),'f')
   for _ in range(32):hh=np.tanh(hh@w['self']+w['obs'][i]+w['bias'])
   pools[i]=hh;fallback.append(i)
 entries=[];n=128;bx=w['obs'][C]+w['bias']
 for a in range(C):
  for z in range(C):
   l=pools[a][rng.integers(len(pools[a]),size=n)];r=pools[z][rng.integers(len(pools[z]),size=n)];hh=rng.uniform(-1,1,(n,H)).astype('f');ok=[]
   for _ in range(32):
    near=l@w['left']+r@w['right'] if 'right' in w else (l+r)@w['left']
    hh=np.tanh(hh@w['self']+near+bx);ok.append((hh@w['out']+w['ob']).argmax(-1)==tab[a,z])
   ok=np.array(ok);per=np.logical_and.accumulate(ok[::-1],axis=0)[::-1];entries.append(dict(a=a,b=z,y=int(tab[a,z]),n=n,correct=int(ok[-1].sum()),tick_correct=ok.sum(1).tolist(),first=np.where(ok.any(0),ok.argmax(0)+1,0).tolist(),persistent=np.where(per.any(0),per.argmax(0)+1,0).tolist(),relapse=int(np.any(ok[:-1]&~ok[1:],axis=0).sum())))
 return dict(entries=entries,fallback=fallback,class_pool_size=[len(p) for p in pools],n=C*C*n,correct=sum(r['correct'] for r in entries))

def eval_all(tab,w):
 out=dict(primitive=primitive(tab,w),native=native(tab,w));pool=None
 for kind,size,n in [('full',3,256),('full',5,128),('full',8,64),('full',12,16),('irregular',256,128),('dag',32,64)]:
  r,p=evaluation(tab,w,kind,size,n,81000+size);out[f'{kind}-{size}']=r
  if p is not None:pool=p
 out['local']=local(tab,w,pool);return out

def snap(w):return {k:v.tolist() for k,v in w.items()}
def main(a):
 start=time.time();panel=json.loads(Path(a.panel).read_text());t=panel['tables'][a.table];tab=np.array(t['operation']);state=params(tab,a.seed);w,m,v,_=state;initial=b.digest(w,m,v)
 counts=train(tab,state,1,a.prefix,False);fork=b.digest(w,m,v);pr=primitive(tab,w);na=native(tab,w);qual=pr['correct']==pr['n'] and na['exact']>=.95
 result=dict(table=t,seed=a.seed,config=dict(prefix=a.prefix,suffix=a.suffix,width=16,noise=.3),initial=initial,fork=fork,prefix_counts=counts,primitive=pr,native=na,qualified=qual,prefix_weights=snap(w))
 print(a.table,a.seed,'qualification',qual,pr['correct'],pr['n'],round(na['exact'],3),flush=True)
 if qual:
  result['branches']={'frozen':dict(weights=snap(w),eval=eval_all(tab,w))}
  for name,noise in [('ordinary',False),('noise',True)]:
   st=copy.deepcopy(state);assert b.digest(*st[:3])==fork
   ct=train(tab,st,a.prefix+1,a.prefix+a.suffix,noise);result['branches'][name]=dict(counts=ct,weights=snap(st[0]),eval=eval_all(tab,st[0]))
  A,B=[result['branches'][n] for n in ('ordinary','noise')];assert all(A['counts'][k]==B['counts'][k] for k in ('attempts','forward_node_ticks','backward_node_ticks','task_sha256','draw_sha256'))
  for k in A['eval']:
   if 'bank_sha256' in A['eval'][k]:assert A['eval'][k]['bank_sha256']==B['eval'][k]['bank_sha256']==result['branches']['frozen']['eval'][k]['bank_sha256']
  print(a.table,a.seed,'ood',*[round(result['branches'][n]['eval']['irregular-256']['registered']['exact'],3) for n in ('frozen','ordinary','noise')],flush=True)
 result['seconds']=time.time()-start;Path(a.out).write_text(json.dumps(result,separators=(',',':'))+'\n')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--table',type=int,required=True);p.add_argument('--seed',type=int,required=True);p.add_argument('--prefix',type=int,default=3000);p.add_argument('--suffix',type=int,default=1200);p.add_argument('--panel',default='panel.json');p.add_argument('--out',required=True);main(p.parse_args())
