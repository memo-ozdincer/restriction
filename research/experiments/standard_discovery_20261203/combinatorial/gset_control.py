from gset_audit import *
from itertools import product
def scalar(M,x,a,b,c,T=48):
 h=np.zeros_like(x);trace=[]
 for _ in range(T):
  h=np.tanh(c*h-a*(M@h.T).T+b*x);trace.append(np.where(h>0,1,-1))
 return np.array(trace)
def setup(A):
 deg=np.asarray(A.sum(1)).ravel();return (diags(1/np.maximum(1,deg))@A).astype('f')
def graph_old(r):
 n=r['n'];e=np.array(r['edges'],int);x,y=e.T;A=csr_matrix((np.ones(2*len(e),dtype='f'),(np.r_[x,y],np.r_[y,x])),shape=(n,n));return setup(A),e,np.array(r['x'],'f')[:4,:,0]
def greedy(A,rng):
 n=A.shape[0];s=np.zeros(n,dtype=int);order=rng.permutation(n)
 for i in order:
  v=int(np.dot(A.data[A.indptr[i]:A.indptr[i+1]],s[A.indices[A.indptr[i]:A.indptr[i+1]]]))
  s[i]=-int(np.sign(v)) if v else int(rng.choice((-1,1)))
 return s
def main():
 start=time.time()
 old=json.loads((SRC/'bank.json').read_text());old=[graph_old(r) for _,sub in [(k,[x for x in old if x['kind']=='cubic' and x['n']==k][:4]) for k in (32,64)] for r in sub]
 vals=[]
 for a,b,c in product((1,2,4,8),(.03,.1,.3,1),(0,.5,1,2)):
  costs=[score(s,e)/len(e) for M,e,x in old for s in scalar(M,x,a,b,c)[-1]]
  vals.append((float(np.mean(costs)),a,b,c))
 vals.sort(reverse=True);top=vals[:4];out=[]
 oldresults=json.load(gzip.open(P/'gset_raw.json.gz','rt'))
 for i in (1,14,35,43,55):
  A,e=read(i);M=setup(A);n=A.shape[0];x=np.random.default_rng(410287+i).standard_normal((4,n),dtype='f');rng=np.random.default_rng(183442+i);m=[]
  for _,a,b,c in top:
   trace=scalar(M,x,a,b,c)
   for k in range(4):
    q=[score(z,e) for z in trace[:,k]];j=int(np.argmax(q));v,moves,s=repair(trace[j,k],A,e);m.append(dict(parameters=[a,b,c],draw=k,values=q,besttick=j+1,repair=v,repair_steps=len(moves),cut=s.tolist()))
  cls=[]
  for kind in ('random','greedy'):
   for j in range(16):
    s=np.where(rng.standard_normal(n)>0,1,-1) if kind=='random' else greedy(A,rng)
    v,moves,last=repair(s,A,e);cls.append(dict(kind=kind,initial=score(s,e),repair=v,steps=len(moves),cut=last.tolist()))
  for r in oldresults['refs']:
   if r['graph']==i:cls.extend(dict(kind=b['name'],initial=b['initial'],repair=b['repair'],steps=b['steps'],cut=b['raw']) for b in r['baseline'])
  best=max(cls,key=lambda a:a['repair']);target=best['repair'];s=np.array(best['cut']);tr=[]
  for j in range(64):
   z=s.copy();idx=rng.choice(n,max(1,n//20),replace=False);z[idx]*=-1;v,moves,last=repair(z,A,e)
   if v>=target:target=v;s=last
   tr.append(dict(proposal=v,best=target,repair_steps=len(moves),kicked=idx.tolist()))
  r=dict(graph=i,scalar=m,classic=cls,ils=tr,ils_cut=s.tolist());out.append(r)
  print(i,'scalarraw',max(max(z['values']) for z in m),'scalarrepair',max(z['repair'] for z in m),'greedyrepair',max(z['repair'] for z in cls if z['kind']=='greedy'),'random',max(z['repair'] for z in cls if z['kind']=='random'),'ILS',target,flush=True)
 with gzip.GzipFile(P/'gset_control.json.gz','wb',mtime=0) as f:f.write(json.dumps(dict(selection=vals,selected=top,seconds=time.time()-start,results=out),separators=(',',':')).encode())
if __name__=='__main__':main()
