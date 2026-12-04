from pathlib import Path
import sys,json,time,numpy as np
from itertools import product
P=Path(__file__).resolve().parent;EX=P.parent;A=EX/'paper2_automated_certification_20261203';sys.path.insert(0,str(A));import synthesize as b
H=16;T=48;EPS=1e-5;PAD=1e-7;R=1.00002
def load(s):
 r=json.load(open(A/'adder_context'/f'K3-noise30-{s}.json'));p=EX/r['source'];assert b.hashfile(p)==r['source_sha'];return p,{k:np.array(v) for k,v in json.load(open(p))['weights'].items()}
def setup(w):
 S=w['self'];N=w['near'];sp=np.maximum(S,0);sn=np.minimum(S,0);np_=np.maximum(N,0);nn=np.minimum(N,0)
 def lin(x,p,n):return np.stack([x[0]@p+x[1]@n,x[1]@p+x[0]@n])
 def F(h,pre,a):
  o=np.array(a)@w['obs']+w['bias'];z=lin(h,sp,sn)+o
  if pre is not None:z+=lin(pre,np_,nn)
  return np.tanh(z)+np.array([[-EPS],[EPS]])
 return F
def contains(a,b):return np.all(a[...,0,:]<=b[...,0,:]) and np.all(a[...,1,:]>=b[...,1,:])
def hull(a,z):
 return np.clip(np.stack([np.minimum(a[...,0,:],z[...,0,:]-PAD),np.maximum(a[...,1,:],z[...,1,:]+PAD)],-2),-R,R)
def trace(F,pre,a):
 h=np.zeros((2,H));out=[h]
 for t in range(T):h=F(h,None if pre is None else pre[t],a);out.append(h)
 return np.array(out)
def margin(w,x):
 return min(float((x[0]@np.maximum(-w['carry'],0)+x[1]@np.minimum(-w['carry'],0)-w['carry_b'][0])),float(x[0]@np.maximum(w['sum'],0)+x[1]@np.minimum(w['sum'],0)+w['sum_b'][0]))
def run(s,K):
 p,w=load(s);F=setup(w);tags=[(0,1,0,0),(1,0,0,0)];source=(0,0,1,0);rec=[]
 # prefix transducer, one trace tube per suffix; edge always shares a single predecessor mode for all times.
 keys=[()]+[k for n in range(1,K+1) for k in product(range(2),repeat=n)];z={():trace(F,None,source)}
 for k in keys[1:]:z[k]=trace(F,z[k[:-1]],tags[k[-1]])
 edges=[(k,(k+(i,))[-K:],i) for k in keys for i in range(2)]
 for sw in range(20):
  changed=0;maxspan=0;minmargin=999
  for k,q,i in edges:
   a=trace(F,z[k],tags[i])
   if not contains(z[q],a):changed+=1;z[q]=hull(z[q],a)
  maxspan=max(float((a[:,1]-a[:,0]).max()) for a in z.values());minmargin=min(margin(w,a[-1]) for k,a in z.items() if k)
  rec.append(dict(sweep=sw,changed=changed,maxspan=maxspan,minmargin=minmargin));print(s,K,rec[-1],flush=True)
  if changed==0:break
  if minmargin<0 and maxspan>1.9:break
 # terminal closure check, monotonic widen tail (requires first T prefix entry in tail; extra independent temporal terminal variation)
 tail={k:z[k][-1].copy() for k in keys};good=changed==0 and minmargin>0
 if good:
  for sw in range(200):
   changes=0
   zz=F(tail[()],None,source)
   if not contains(tail[()],zz):tail[()]=hull(tail[()],zz);changes+=1
   for k,q,i in edges:
    a=F(tail[q],tail[k],tags[i])
    if not contains(tail[q],a):tail[q]=hull(tail[q],a);changes+=1
   m=min(margin(w,a) for k,a in tail.items() if k)
   if m<=0 or changes==0:break
  good=changes==0 and m>0; rec.append(dict(tail_closure=sw,terminal_margin=m,changes=changes))
 ret=dict(stream=s,K=K,source_sha=b.hashfile(p),records=rec,candidate=good)
 if good:ret.update(keys=[list(x) for x in keys],edges=[[list(k),list(q),i] for k,q,i in edges],traces=[z[k].tolist() for k in keys],tail=[tail[k].tolist() for k in keys])
 (P/f'trace-{s}-{K}.json').write_text(json.dumps(ret,indent=2)+'\n')
if __name__=='__main__':
 for s,K in product((1,2),range(2,6)):run(s,K)
