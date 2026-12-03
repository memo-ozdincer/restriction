import json,hashlib,time,sys,platform,gzip
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix,diags
from scipy.sparse.linalg import eigsh
P=Path(__file__).resolve().parent;SRC=P.parents[1]/'noise_combinatorial_optimization'
def read(i):
 p=P/f'G{i}';a=np.loadtxt(p,dtype=int,skiprows=1);n,m=map(int,p.read_text().splitlines()[0].split());assert len(a)==m and (a[:,2]==1).all()
 e=a[:,:2]-1;assert len(np.unique(np.sort(e,axis=1),axis=0))==m and (e[:,0]!=e[:,1]).all()
 x,y=e.T;adj=csr_matrix((np.ones(2*m,dtype='f'),(np.r_[x,y],np.r_[y,x])),shape=(n,n));return adj,e
def score(s,e):return int(np.sum(s[e[:,0]]!=s[e[:,1]]))
def gains(s,A,e):
 g=(s*(A@s)).astype(int);x,y=e.T;pair=g[x]+g[y]-2*s[x]*s[y];return g,pair
def repair(s,A,e,pair=True):
 s=s.copy();start=score(s,e);moves=[];x,y=e.T
 while True:
  g,g2=gains(s,A,e);j=int(g.argmax());k=int(g2.argmax())
  if g[j]>0:
   s[j]*=-1;moves.append((int(g[j]),j))
  elif pair and g2[k]>0:
   s[x[k]]*=-1;s[y[k]]*=-1;moves.append((int(g2[k]),int(x[k]),int(y[k])))
  else:break
 assert score(s,e)==start+sum(m[0] for m in moves)
 return score(s,e),moves,s
def main():
 start=time.time();allr=[];cases=[];refs=[]
 for i in (1,14,35,43,55):
  A,e=read(i);n=A.shape[0];rng=np.random.default_rng(410287+i);x=rng.standard_normal((4,n),dtype='f');degree=np.asarray(A.sum(1)).ravel();obs=np.stack([x,np.broadcast_to(degree/3,(4,n))],-1);M=(diags(1/np.maximum(1,degree))@A).astype('f')
  L=diags(degree)-A;_,eig=eigsh(L,k=1,which='LA',v0=np.random.default_rng(i).normal(size=n));baseline=[]
  for name,s in [('spectral',np.where(eig[:,0]>0,1,-1))]+[(f'random-{j}',np.where(z>0,1,-1)) for j,z in enumerate(x)]:
   v,moves,last=repair(s,A,e);baseline.append(dict(name=name,initial=score(s,e),repair=v,steps=len(moves),raw=last.tolist()))
  refs.append(dict(graph=i,n=n,m=len(e),sha256=hashlib.sha256((P/f'G{i}').read_bytes()).hexdigest(),baseline=baseline))
  for seed in range(42,46):
   p=SRC/'results'/f'cut-{seed}-fixed.json';w={k:np.array(v,dtype='f') for k,v in json.load(open(p))['weights'].items()};h=np.zeros((4,n,16),'f');bx=obs@w['obs']+w['bias'];signs=[];vals=[];opt1=[];opt2=[]
   for t in range(48):
    near=(M@h.transpose(1,0,2).reshape(n,-1)).reshape(n,4,16).transpose(1,0,2);h=np.tanh(h@w['self']+near@w['near']+bx);s=np.where(h@w['out']+w['ob'][0]>0,1,-1);signs.append(s);vals.append([score(z,e) for z in s]);g=[gains(z,A,e) for z in s];opt1.append([int(v[0].max())<=0 for v in g]);opt2.append([int(v[0].max())<=0 and int(v[1].max())<=0 for v in g])
   signs=np.array(signs);vals=np.array(vals);opt1=np.array(opt1);opt2=np.array(opt2);rr=[]
   for j in range(4):
    hits=[]
    for t in range(47):
      if opt1[t,j] and vals[t+1,j]>vals[t,j]:
       hit=dict(graph=i,seed=seed,draw=j,tick=t+1,score=int(vals[t,j]),nextscore=int(vals[t+1,j]),optimal2=bool(opt2[t,j]),changes=int((signs[t,j]!=signs[t+1,j]).sum()),before=signs[t,j].tolist(),after=signs[t+1,j].tolist());cases.append(hit);hits.append(t+1)
    tbest=int(vals[:,j].argmax());startcut=signs[47,j];v,moves,last=repair(startcut,A,e);vbest,mbest,lastbest=repair(signs[tbest,j],A,e)
    rr.append(dict(draw=j,values=vals[:,j].tolist(),opt1=opt1[:,j].tolist(),opt2=opt2[:,j].tolist(),improving_local_exits=hits,repair_final=v,repair_final_steps=len(moves),repair_best=vbest,repair_best_steps=len(mbest),besttick=tbest+1,finalcut=startcut.tolist(),repaired=last.tolist()))
   allr.append(dict(graph=i,seed=seed,weights_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),rows=rr));print('G',i,'seed',seed,'best neural',int(vals.max()),'best repair',max(z['repair_best'] for z in rr),'opt1',int(opt1.sum()),'opt2',int(opt2.sum()),'cases',len(cases),flush=True)
 result=dict(seconds=time.time()-start,platform=platform.platform(),numpy=np.__version__,refs=refs,rows=allr,cases=cases)
 with gzip.GzipFile(P/'gset_raw.json.gz','wb',mtime=0) as f:f.write(json.dumps(result,separators=(',',':')).encode())
 for r in refs:
  print(r['graph'],[(b['name'],b['initial'],b['repair']) for b in r['baseline']])
if __name__=='__main__':main()
