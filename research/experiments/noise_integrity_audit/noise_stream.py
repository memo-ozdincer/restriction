"""Reconstruct every effective Gaussian tensor, checking sampled actual-call hashes."""
import hashlib,importlib.util,json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
def load(name):
 s=importlib.util.spec_from_file_location(name,ROOT/(name+'.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
class Stats:
 def __init__(self):self.n=0;self.s=np.zeros(5)
 def add(self,x,y):
  x=np.asarray(x,'d').ravel();y=np.asarray(y,'d').ravel();self.n+=len(x);self.s += [x.sum(),y.sum(),x@x,y@y,x@y]
 def corr(self):
  a,b,c,d,e=self.s/self.n;return float((e-a*b)/np.sqrt((c-a*a)*(d-b*b)))
def main():
 results=[]
 for kind,H in [('original',16),('tiny',2)]:
  m=load('nand' if kind=='original' else 'capacity');r=json.loads((ROOT/'results'/f'{kind}-noise30.json').read_text());checks={v['update']:v['sha256'] for v in r['noise_records']}
  tr=np.random.default_rng(10042);pr=np.random.default_rng(30042);sha=set();s=ss=0.;n=0;corr={k:Stats() for k in ('tick','replica','node','channel','target','gate_value','leaf_value')};bad=0;hashes=0
  for i in range(1,3001):
   d=int(tr.integers(1,min(3,1+(i-1)//300)+1))
   if kind=='original':x,y,ch=m.tasks(tr,24,d,'full')
   else:ch=m.tree(depth=d);x,y=m.tasks('nand',tr,24,ch)
   x=np.repeat(x,8,0);y=np.repeat(y,8);e=pr.standard_normal((6,192,len(ch),H),dtype='f')*.3
   if kind=='original':pr.standard_normal(192,dtype='f')
   if i<=1800:continue
   h=hashlib.sha256(e.tobytes()).hexdigest();assert h not in sha;sha.add(h)
   if i in checks:assert h==checks[i],(kind,i,e.shape,h,checks[i]);hashes+=1
   n+=e.size;s+=float(e.sum(dtype='d'));ss+=float(np.square(e.astype('d')).sum());bad+=int(np.all(e[:,1:]==e[:,:-1],axis=(0,2,3)).sum())
   # Exact correlations, using selected coordinates consistently across all updates.
   corr['tick'].add(e[1:,:,:,0],e[:-1,:,:,0]);corr['replica'].add(e[:,::8,:,0],e[:,1::8,:,0]);corr['node'].add(e[:,:,1:,0],e[:,:,:-1,0]);corr['channel'].add(e[:,:,:,1],e[:,:,:,0]);corr['target'].add(e.mean((0,2,3)),y)
   v=x[:,:,1].astype(int);leaf=ch[:,0]<0
   for j in range(len(ch)-1,-1,-1):
    a,b=ch[j]
    if a>=0:v[:,j]=1-v[:,a]*v[:,b]
   corr['gate_value'].add(e.mean((0,3))[:,~leaf],v[:,~leaf]);corr['leaf_value'].add(e.mean((0,3))[:,leaf],v[:,leaf])
  out=dict(kind=kind,tensors=len(sha),elements=n,mean=s/n,std=float(np.sqrt(ss/n-(s/n)**2)),identical_adjacent_rollouts=bad,sampled_actual_hashes_matched=hashes,correlations={k:v.corr() for k,v in corr.items()});results.append(out);print(out,flush=True)
 (ROOT/'noise_stream.json').write_text(json.dumps(results,indent=2)+'\n')
if __name__=='__main__':main()
