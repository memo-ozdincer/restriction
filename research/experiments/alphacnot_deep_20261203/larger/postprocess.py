import sys,json,gzip,itertools,time
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent

def state(x):return tuple(sum(int(x[i][j])<<j for j in range(len(x))) for i in range(len(x)))
def apply(s,a,A):i,j=A[a];out=list(s);out[j]^=out[i];return tuple(out)
def verify(s,seq,A):
 n=len(s);truth=np.array([sum(((r&x).bit_count()%2)<<i for i,r in enumerate(s)) for x in range(1<<n)],np.uint16)
 for a in seq:i,j=A[a];truth^=((truth>>i)&1)<<j
 return np.array_equal(truth,np.arange(1<<n))
def erase(s,seq,A):
 st=[s];ix={s:0};out=[];cur=s
 for a in seq:
  cur=apply(cur,a,A)
  if cur in ix:
   i=ix[cur]
   for v in st[i+1:]:del ix[v]
   st=st[:i+1];out=out[:i]
  else:ix[cur]=len(st);st.append(cur);out.append(a)
 return out
def cancel(seq,A):
 out=[]
 for a in seq:
  u,v=A[a];j=len(out)-1
  while j>=0:
   b=out[j];x,y=A[b]
   if b==a:out.pop(j);break
   if v==x or y==u:break
   j-=1
  else:j=-1
  # If no identical gate was removed, append; condition based on removed flag more robust.
  if j<0 or b!=a:out.append(a)
 return out
def reduce(s,seq,A):
 assert verify(s,seq,A);out=list(seq)
 while True:
  z=erase(s,out,A);z=cancel(z,A);assert verify(s,z,A)
  if len(z)==len(out):return z
  out=z
def main():
 t=time.time();summ={};raw={}
 for n in (6,7,8):
  A=list(itertools.permutations(range(n),2));AI={a:i for i,a in enumerate(A)};d=json.load(gzip.open(P/f'{n}-raw.json.gz','rt'));pmh=json.load(gzip.open(P/f'{n}-pmh_raw.json.gz','rt'));states=[state(x) for x in d['gold']];z={};rx={}
  for mode,v in d['models'].items():
   bas=[];port=[];row=[]
   for i,s in enumerate(states):
    base=v['mcts'][i];b=reduce(s,base['sequence'],A) if base['solved'] else [];bas.append(len(b) if base['solved'] else 100);rr=[]
    for a in v['greedy'][i][1:]:
     good=a['status']=='solved';q=reduce(s,a['sequence'],A) if good else [];rr.append(dict(length=len(q) if good else 100,sequence=q))
    q=min(rr,key=lambda a:a['length']);port.append(q['length']);row.append(dict(index=i,mcts_raw=base['length'],mcts_reduced=bas[-1],mcts_sequence=b,portfolio_raw=min(a['length'] for a in v['greedy'][i][1:]),portfolio_reduced=q['length'],portfolio_sequence=q['sequence']))
   a=np.array(bas);c=np.array(port);z[mode]=dict(mcts_reduced_mean=float(a.mean()),portfolio_reduced_mean=float(c.mean()),portfolio_better=int((c<a).sum()),portfolio_equal=int((c==a).sum()),portfolio_worse=int((c>a).sum()));rx[mode]=row
  pm=[]
  for i,s in enumerate(states):q=min(len(reduce(s,[AI[tuple(a)] for a in r['sequence']],A)) for r in pmh[i][1:]);pm.append(q)
  z['pmh_reduced_mean']=float(np.mean(pm));summ[str(n)]=z;raw[str(n)]=rx;print(n,z,flush=True)
 (P/'postprocess.json').write_text(json.dumps(dict(wall_seconds=time.time()-t,summary=summ,raw=raw),indent=2))
if __name__=='__main__':main()
