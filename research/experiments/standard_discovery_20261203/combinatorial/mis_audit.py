import json,gzip,time,hashlib,sys
from pathlib import Path
from functools import lru_cache
import numpy as np
P=Path(__file__).resolve().parent;SRC=P.parents[1]/'noise_combinatorial_optimization'
def bits(mask):
 while mask:
  z=mask&-mask;yield z.bit_length()-1;mask^=z
def main():
 start=time.time();bank=[r for r in json.load(open(SRC/'bank.json')) if r['kind']=='cubic' and r['n'] in (16,20)];rows=[];cases=[]
 for rix,r in enumerate(bank):
  n=r['n'];e=np.array(r['edges']);A=np.zeros((n,n),'f');A[e[:,0],e[:,1]]=A[e[:,1],e[:,0]]=1;adj=[sum(1<<j for j in np.flatnonzero(A[i]).tolist()) for i in range(n)]
  @lru_cache(None)
  def alpha(s):
   if s==0:return 0
   v=max(bits(s),key=lambda i:(adj[i]&s).bit_count());return max(alpha(s&~(1<<v)),1+alpha(s&~(adj[v]|(1<<v))))
  def trajectory(x,w=None):
   s=(1<<n)-1;path=[];tr=[];target=alpha(s)
   while s:
    legal=list(bits(s));deg=np.array([(adj[i]&s).bit_count() for i in range(n)]);q={i:1+alpha(s&~(adj[i]|1<<i)) for i in legal};mindeg=min(deg[legal]);minset=[i for i in legal if deg[i]==mindeg];mv=max(q[i] for i in minset)
    if w is None:act=max(minset,key=lambda i:x[i,0]);z=None
    else:
     live=np.array([bool(s>>i&1) for i in range(n)]);B=A*live[:,None]*live[None,:];d=B.sum(1);obs=x.copy();obs[:,1]=d/3;M=B/np.maximum(1,d[:,None]);h=np.zeros((n,16),'f');bx=obs@w['obs']+w['bias']
     for _ in range(3):h=np.tanh(h@w['self']+(M@h)@w['near']+bx)
     z=h@w['out']+w['ob'][0];act=max(legal,key=lambda i:z[i])
    record=dict(s=s,act=act,degree=int(deg[act]),min_degree=int(mindeg),opt=alpha(s),values=q,degree_vector=deg.tolist(),minset=minset,logits=None if z is None else z.tolist(),minbest=mv,actvalue=q[act])
    tr.append(record);path.append(act);s&=~(adj[act]|1<<act)
   assert len(set(path))==len(path) and not any(A[i,j] for i in path for j in path)
   assert target-len(path)==sum(z['opt']-z['actvalue'] for z in tr)
   return tr,path
  for j,x in enumerate(np.array(r['x'],'f')[:4]):
   b,bpath=trajectory(x)
   for seed in range(42,46):
    p=SRC/'sequential_mis/results'/f'{seed}-fixed.json';w={k:np.array(v,'f') for k,v in json.load(open(p))['weights'].items()}
    t,path=trajectory(x,w);row=dict(graph=rix,seed=seed,draw=j,n=n,edges=r['edges'],feature=x.tolist(),opt=alpha((1<<n)-1),learned=path,mindeg=bpath,trace=t,baseline=b)
    rows.append(row)
    for k,a in enumerate(t):
     if a['minbest']<a['opt'] and a['actvalue']==a['opt']:cases.append(dict(row=len(rows)-1,step=k))
  print(rix,n,'cases',len(cases),flush=True)
 with gzip.GzipFile(P/'mis_raw.json.gz','wb',mtime=0) as f:f.write(json.dumps(dict(rows=rows,necessary_cases=cases,seconds=time.time()-start),separators=(',',':')).encode())
if __name__=='__main__':main()
