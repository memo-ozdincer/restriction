from pathlib import Path
import sys,json,numpy as np,time
P=Path(__file__).resolve().parent;A=P.parent/'paper2_automated_certification_20261203';sys.path.insert(0,str(A));from wave import src

def bank(W,prop):
 n=2*(2**W if prop else 4**W);x=np.zeros((n,W+1,4));x[:,0,2]=1;x[:,0,3]=np.arange(n)%2;idx=np.arange(n)//2
 for j in range(W):
  x[:,j+1,0]=(idx>>(j if prop else 2*j))&1;x[:,j+1,1]=1-x[:,j+1,0] if prop else (idx>>(2*j+1))&1
 y=np.zeros((n,W+1),int);c=x[:,0,3].astype(int)
 for j in range(W):
  v=(x[:,j+1,0]+x[:,j+1,1]).astype(int)+c;y[:,j]=v%2;c=v//2
 y[:,-1]=c;return x,y

def run(s,W,prop):
 p,w=src(s,(1,0),0);x,y=bank(W,prop);out=[];minmargin=np.inf;wrong={0:0,256:0,512:0};ticks=0;start=time.monotonic()
 for i in range(0,len(x),512):
  z=x[i:i+512];gold=y[i:i+512];h=np.zeros((len(z),W+1,16));pstate=np.zeros_like(h);off=z@w['obs']+w['bias'];tmax=256
  for t in range(1,513):
   pstate[:,1:]=h[:,:-1];h=np.tanh(h@w['self']+pstate@w['near']+off);ticks+=len(z)*(W+1)
   if t not in (256,512):continue
   q=np.concatenate([h[:,1:]@w['sum']+w['sum_b'][0],h[:,-1:]@w['carry']+w['carry_b'][0]],1);m=(gold*2-1)*q;bad=np.any(m<=0,1);wrong[t]+=int(bad.sum());minmargin=min(minmargin,float(m.min()))
   if t==256 and not np.any(bad):break
   if t==512:
    pstate[:,1:]=h[:,:-1];rr=np.max(np.abs(np.tanh(h@w['self']+pstate@w['near']+off)-h),axis=(1,2));out.extend(dict(i=i+int(j),input=z[j].tolist(),gold=gold[j].tolist(),logits=q[j].tolist(),residual=float(rr[j]),h=h[j].tolist()) for j in np.flatnonzero(bad))
 r=dict(stream=s,width=W,propagate=prop,n=len(x),wrong256=wrong[256],wrong512amongwrong256batch=wrong[512],min_margin=minmargin,seconds=time.monotonic()-start,node_ticks=ticks,witnesses=out[:10]);print({k:v for k,v in r.items() if k!='witnesses'},flush=True);return r
if __name__=='__main__':
 for s in (1,2):
  for W,p in ((6,False),(12,True)):
   r=run(s,W,p);(P/f'counterexample-{s}-{W}-{int(p)}.json').write_text(json.dumps(r,indent=2)+'\n')
