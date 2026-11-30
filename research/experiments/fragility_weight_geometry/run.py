import importlib.util, json,sys,hashlib,itertools,time
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent
def load(n,path):
 s=importlib.util.spec_from_file_location(n,path);m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);return m
def read(f):return {k:np.array(v,'f') for k,v in json.loads(f.read_text())['weights'].items()}
def norm(w):return float(np.sqrt(sum(np.sum(v.astype('d')**2) for v in w.values())))
def diff(a,b):return {k:a[k]-b[k] for k in a}
def moved(w,d,r):
 n=norm(d);assert n>0
 return {k:(w[k]+np.float32(r/n)*d[k]).astype('f') for k in w}
def direction(w,seed,block=None):
 rng=np.random.default_rng(seed)
 return {k:(rng.standard_normal(v.shape,dtype=np.float32) if block is None or k==block else np.zeros_like(v)) for k,v in w.items()}
def eval_add(w):
 o={}
 for width,tick in ((5,6),(32,64)):
  x,y=add_banks[width];p,_,_=add.forward(w,x,tick);q=np.where(y,p,1-p).astype('d')
  greedy=(p>.5).astype(np.int64);wins=np.all(greedy==y,1)
  assert np.array_equal(wins,[add.verify(z,b) for z,b in zip(x,greedy)])
  o[str(width)]={'exact':float(np.prod(q,1).mean()),'greedy':int(wins.sum()),'n':len(y),'bit':float(q.mean())}
 return o
def eval_corr(w):
 return {'same':cor.evaluate(w,corr_banks['same'],6),'long':cor.evaluate(w,corr_banks['long'],18)}
def main():
 global add,cor,add_banks,corr_banks
 add=load('weight_add',root.parent/'noise_addition_selected/base.py')
 cor=load('weight_corr',root.parent/'internal_compute_puzzle/run.py')
 add_banks={w:add.tasks(np.random.default_rng(79111+w),64,w,'random') for w in (5,32)}
 for x,y in add_banks.values():assert all(add.verify(a,b) for a,b in zip(x,y))
 corr_banks={'same':cor.bank(79101,64,2,1,2),'long':cor.bank(79102,64,2,4,6)}
 groups=[('addition',root.parent/'noise_addition_selected/results',('fixed','noise10','noise30','logit'),range(3),eval_add),
         ('corridor',root.parent/'noise_aggressive_panel/results/noise_localization/results',('fixed','all'),range(42,46),eval_corr)]
 out=[];fc=[]
 for family,path,modes,seeds,evaluate in groups:
  for seed in seeds:
   ordinary=read(path/f'fixed-{seed}.json')
   for mode in modes:
    print(family,mode,seed,flush=True)
    f=path/f'{mode}-{seed}.json';w=read(f);scale=norm(w)
    row={'family':family,'mode':mode,'seed':seed,'source_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'norm':scale,'base':evaluate(w),'perturb':[]}
    dirs=[('random',str(j),direction(w,82100+j)) for j in range(4)]
    if mode!='fixed':dirs.append(('toward_fixed','paired',diff(ordinary,w)))
    for kind,tag,d in dirs:
     if norm(d)==0:continue
     for r in (.0001,.0003,.001,.003,.01,.03):
      for sign in (-1,1):
       z=moved(w,d,sign*r*scale)
       row['perturb'].append({'kind':kind,'tag':tag,'relative':r,'sign':sign,'actual':norm(diff(z,w))/scale,'eval':evaluate(z)})
    for k in w:
     for sign in (-1,1):
      z=moved(w,direction(w,82201,k),sign*.003*scale)
      row['perturb'].append({'kind':'block','tag':k,'relative':.003,'sign':sign,'actual':norm(diff(z,w))/scale,'eval':evaluate(z)})
    out.append(row)
    (root/'results.json').write_text(json.dumps({'rows':out,'averages':fc},indent=2)+'\n')
  if family=='addition':
   w=[read(path/f'noise30-{s}.json') for s in seeds]
   for ids in [(0,1),(0,2),(1,2),(0,1,2)]:
    z={k:np.mean([w[i][k] for i in ids],axis=0).astype('f') for k in w[0]}
    rec={'streams':ids,'base':evaluate(z),'perturb':[]}
    for j in range(4):
     for sign in (-1,1):
      zz=moved(z,direction(z,82100+j),sign*.003*norm(z));rec['perturb'].append(evaluate(zz))
    fc.append(rec)
 (root/'results.json').write_text(json.dumps({'rows':out,'averages':fc},indent=2)+'\n')
if __name__=='__main__':main()
