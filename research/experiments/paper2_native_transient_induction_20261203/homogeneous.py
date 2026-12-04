from pathlib import Path
import sys,json,numpy as np
P=Path(__file__).resolve().parent;A=P.parent/'paper2_automated_certification_20261203';sys.path.insert(0,str(A));import synthesize as b

def run(s,ab,c,W=128,T=512):
 r=json.load(open(A/'adder_context'/f'K3-noise30-{s}.json'));p=P.parent/r['source'];assert b.hashfile(p)==r['source_sha'];w={k:np.array(v) for k,v in json.load(open(p))['weights'].items()};S,N=w['self'],w['near'];x=np.zeros((W+1,4));x[0,2:]=[1,c];x[1:,:2]=ab;o=x@w['obs']+w['bias'];l=u=np.zeros((W+1,len(w['bias'])));sp=np.maximum(S,0);sn=np.minimum(S,0);np_=np.maximum(N,0);nn=np.minimum(N,0);res=[np.stack([l,u],1)];eps=b.EPS
 def pre(a):return np.vstack([np.zeros((1,a.shape[1])),a[:-1]])
 for t in range(1,T+1):
  l,u=np.tanh(l@sp+u@sn+pre(l)@np_+pre(u)@nn+o)-eps,np.tanh(u@sp+l@sn+pre(u)@np_+pre(l)@nn+o)+eps
  res.append(np.stack([l,u],1))
  if t in (16,32,64,128,256,512):
   def margin(k,y):
    v=w[k]*(1 if y else -1);v=w[k+'_b'][0]*(1 if y else -1)+l@np.maximum(v,0)+u@np.minimum(v,0);return v
   print(s,ab,c,t,(margin('carry',c)[1:]>0).sum(),(margin('sum',1-c)[1:]>0).sum(),np.max(u-l),flush=True)
 return np.array(res)
if __name__=='__main__':
 for s in (1,2):
  for ab in ([1,0],[0,1]):
   for c in (0,1):
    r=run(s,ab,c);np.savez_compressed(P/f'homogeneous-{s}-{ab[0]}{ab[1]}-{c}.npz',tube=r)
