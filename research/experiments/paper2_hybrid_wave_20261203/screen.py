from pathlib import Path
import sys,json,time,numpy as np
from itertools import product
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'paper2_relational_trace_20261203'));from trace import load,EPS,H
# Each key is ((incoming carry,tag),...), where tag is 2*a+b. Every
# edge preserves actual binary carry truth and suffix, including resets.
def graph(K):
 keys=[]
 for c in range(2):
  for ts in product(range(4),repeat=K):
   past=[];v=c
   for a in ts:past.append((v,a));v=(v+a//2+a%2)//2
   keys.append(tuple(past))
 ind={k:i for i,k in enumerate(keys)};pre=np.full((len(keys),4),-1,int);edges=[]
 for i,k in enumerate(keys):
  c,a=k[-1];v=(c+a//2+a%2)//2
  for a in range(4):
   q=(k+((v,a),))[-K:];j=ind[q];edges.append((i,j,a))
   col=(pre[j]>=0).sum();assert col<4;pre[j,col]=i
 return keys,np.array(edges),pre

def setup(w,keys):
 S,N=w['self'],w['near'];sp=np.maximum(S,0);sn=np.minimum(S,0);np_=np.maximum(N,0);nn=np.minimum(N,0)
 tags=np.array([(k[-1][1]//2,k[-1][1]%2,0,0) for k in keys]);obs=tags@w['obs']+w['bias']
 def step(lo,hi,pl,ph):
  return np.tanh(lo@sp+hi@sn+pl@np_+ph@nn+obs)-EPS,np.tanh(hi@sp+lo@sn+ph@np_+pl@nn+obs)+EPS
 return step

def report(w,keys,lo,hi):
 tags=np.array([k[-1] for k in keys]);v=tags[:,0]+tags[:,1]//2+tags[:,1]%2
 m=[]
 for label,gold in [('sum',v%2),('carry',v//2)]:
  a=w[label]*(2*gold-1)[:,None];ls=(lo*np.maximum(a,0)+hi*np.minimum(a,0)).sum(-1)+w[label+'_b'][0]*(2*gold-1);m.append(ls)
 marg=np.minimum(*m);i=int(np.argmin(marg));return {'margin':float(marg[i]),'bad':int((marg<=0).sum()),'key':keys[i],'width':float((hi-lo).max()),'wide':int(((hi-lo).max(-1)>1).sum())}
def run(s,K):
 p,w=load(s);keys,edges,pre=graph(K);step=setup(w,keys);mask=pre>=0;n=len(keys);assert np.all(mask.any(axis=-1));pre=np.maximum(0,pre)
 def prev(lo,hi):return np.where(mask[...,None],lo[pre],np.inf).min(1),np.where(mask[...,None],hi[pre],-np.inf).max(1)
 lo=np.zeros((n,H));hi=lo.copy();records=[];t0=time.time()
 # D=48 time-indexed warmup before source influence. For each phase, each
 # cell and predecessor correspond to same t-1 pre-wave and a grammar edge.
 for t in range(1,49):
  pl,ph=prev(lo,hi);lo,hi=step(lo,hi,pl,ph);q=report(w,keys,lo,hi);q['tick']=t;records.append(q)
 def closure(lo,hi,prevlo=None,prevhi=None,maxit=200):
  for t in range(maxit):
   pl,ph=prev(lo,hi);l,h=step(lo if prevlo is None else prevlo,hi if prevhi is None else prevhi,pl,ph)
   if np.all(l>=lo) and np.all(h<=hi):return lo,hi,True,t
   lo=np.clip(np.minimum(lo,l-1e-7),-1.00002,1.00002);hi=np.clip(np.maximum(hi,h+1e-7),-1.00002,1.00002)
  return lo,hi,False,maxit
 lo,hi,good,t=closure(lo-1e-7,hi+1e-7);q=report(w,keys,lo,hi);q.update(closed=good,sweeps=t)
 out={'stream':s,'K':K,'modes':n,'edges':len(edges),'warmup':records,'prewave':q,'seconds':time.time()-t0}
 # A warmup box that wraps the recurrence may still permit a post-wave
 # proof if arrival creates strong reset. Seed phase boxes from exact
 # learned-model simulation of representative full suffix strings + source.
 # All possible states aren't assumed equal to these seeds, and this stage
 # only screens the necessary inclusions for a wider hybrid certificate.
 phase=[];oldl,oldh=lo,hi
 seeds=[]
 for k in keys:
  v=k[0][0];tags=[x[1] for x in k];S=w['self'];N=w['near'];obs=np.array([[0,0,1,v]]+[[a//2,a%2,0,0] for a in tags])@w['obs']+w['bias'];a=np.zeros((K+1,H));r=[]
  for t in range(1,K+26):
   a=np.tanh(a@S+np.r_[np.zeros((1,H)),a[:-1]]@N+obs)
   if t>=K:r.append(a[-1].copy())
  seeds.append(r)
 seeds=np.asarray(seeds)
 for ph in range(25):
  low,high=seeds[:,ph]-1e-5,seeds[:,ph]+1e-5
  low,high,ok,t=closure(low,high,oldl,oldh);v=report(w,keys,low,high);v.update(phase=ph,closed=ok,sweeps=t);phase.append(v);oldl,oldh=low,high
  if ph>=4 and v['wide']==n and v['bad']==n:break
 out['phases']=phase;(P/f'screen-{s}-{K}.json').write_text(json.dumps(out,indent=2));print(s,K,'prewave',q,'phase',phase[-1],flush=True)
if __name__=='__main__':
 for s,K in product((1,2),range(2,8)):run(s,K)
