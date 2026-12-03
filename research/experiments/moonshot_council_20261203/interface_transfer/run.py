import sys,json,hashlib,gzip
from pathlib import Path
import numpy as np
ROOT=Path(__file__).parent;M=ROOT.parents[1]/'noise_mixed_operator_transfer'
# load source under distinct alias; original imports trainer
import importlib.util
sys.path.insert(0,str(M));spec=importlib.util.spec_from_file_location('mixorig',M/'run.py');orig=importlib.util.module_from_spec(spec);spec.loader.exec_module(orig)
rng=np.random.default_rng(903201);banks={}
c=orig.tr.tree(depth=2);banks['enum2']=(c,*orig.enum(c,mixed=True))
c=orig.tr.tree(depth=8);banks['mixed8']=(c,*orig.tasks(c,rng,512,'mixed',True))
tiny=orig.tr.tree(depth=1);lf=tiny[:,0]<0
out=[];raw={}
for mode in ('fixed','noise30'):
 for name in (f'p1-172-{mode}',f'p2-hom-172-{mode}',f'p2-mix-172-{mode}'):
  f=M/'results'/f'{name}.json';d=json.load(open(f));w={k:np.array(v,'f') for k,v in d['weights'].items()}
  table=[]
  for k in (0,1):
   tx,ty=orig.enum(tiny,tag=k);tab=orig.predict(w,tx,tiny,6).argmax(-1)[:,0].reshape(3,3)
   table.append(tab)
  table=np.array(table);row=dict(name=name,sha=hashlib.sha256(f.read_bytes()).hexdigest(),table=table.tolist(),primitive_entries_correct=int((table==orig.TABS).sum()),banks={})
  for key,(c,x,y) in banks.items():
   T=6 if orig.depth(c)<=3 else 2*(orig.depth(c)+1);native=np.concatenate([orig.predict(w,x[j:j+32],c,T).argmax(-1) for j in range(0,len(x),32)])
   # Exact memoized network calls: table derived solely from frozen actual network, no true labels.
   pred=np.zeros_like(y);leaves=c[:,0]<0;pred[:,leaves]=x[:,leaves,:3].argmax(-1);tag=x[:,:,3:].argmax(-1)
   for i in range(len(c)-1,-1,-1):
    a,b=c[i]
    if a>=0:pred[:,i]=table[tag[:,i],pred[:,a],pred[:,b]]
   assert np.array_equal(y,orig.oracle(c,x))
   r=dict(n=len(x),native_root=int((native[:,0]==y[:,0]).sum()),refresh_root=int((pred[:,0]==y[:,0]).sum()),native_all=int((native==y).all(1).sum()),refresh_all=int((pred==y).all(1).sum()),native_node_ticks=int(len(x)*len(c)*T),refresh_node_ticks=int(len(x)*int((~leaves).sum())*3*6),native_wrong_with_correct_root_children=int(((native[:,0]!=y[:,0])&(native[:,c[0]]==y[:,c[0]]).all(1)).sum()))
   row['banks'][key]=r
   for s,a in [('graph',c),('inputs',x),('truth',y),('native',native),('refresh',pred)]:raw[name+'-'+key+'-'+s]=a
  out.append(row);print(name,row['primitive_entries_correct'],row['banks'],flush=True)
np.savez_compressed(ROOT/'raw.npz',**raw)
(ROOT/'results.json').write_text(json.dumps(out,indent=2))
