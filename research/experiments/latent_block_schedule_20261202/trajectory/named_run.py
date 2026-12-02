import argparse,copy,json,hashlib,time,inspect
from pathlib import Path
import numpy as np
import stability as s
ROOT=Path(__file__).resolve().parent
# Identical named evaluation implementation, only independently fixed RNG seed changed.
source=inspect.getsource(s.named_eval);assert source.count('740222')==1
ns=dict(s.__dict__);exec(source.replace('740222','740333'),ns);ev=ns['named_eval']
def mean(ws):return {k:np.mean([w[k] for w in ws],axis=0,dtype=np.float32) for k in ws[0]}
def main(a):
 t=time.time();d=a.domain;seed=a.seed;b=s.b;n=s.n;w=n.init(d,np.random.default_rng(seed),2 if d=='nand' else 16);m={k:np.zeros_like(v) for k,v in w.items()};v={k:np.zeros_like(v) for k,v in w.items()};state=(w,m,v,[np.random.default_rng(seed+i) for i in (10000,20000,30000,50000)])
 prefix=s.train(None,d,state,1,1800,'fixed');start=b.digest(w,m,v);frozen=copy.deepcopy(w);snaps={'t0':frozen};counts=[]
 for i in range(1801,3001,300):counts.append(s.train(None,d,state,i,i+299,'fixed'));snaps[f't{i+299-1800}']=copy.deepcopy(w)
 fixed=json.loads((ROOT/'named_inputs'/f'{d}-{seed}-fixed.json').read_text());noise=json.loads((ROOT/'named_inputs'/f'{d}-{seed}-noise30.json').read_text());assert start==fixed['fork']==noise['fork'];assert s.f.snap(w)==fixed['weights'],(d,seed)
 for k in ('attempts','wins','mixed','forward_node_ticks','backward_node_ticks'):assert sum(cc[k] for cc in counts)==fixed['counts'][k]
 variants=snaps|{'mean4':mean([snaps[f't{i}'] for i in (300,600,900,1200)]),'mean5':mean(list(snaps.values())),'noise':{k:np.asarray(v,dtype=np.float32) for k,v in noise['weights'].items()}}
 for alpha in (.25,.5,.75):variants[f'interp{alpha}']={k:(1-alpha)*frozen[k]+alpha*w[k] for k in w}
 E={k:ev(d,obj) for k,obj in variants.items()};out=dict(domain=d,seed=seed,fork=start,counts=counts,source_fixed=fixed['mode'],source_noise=noise['mode'],eval=E,weights={k:s.f.snap(v) for k,v in variants.items()},seconds=time.time()-t,numpy=np.__version__);Path(a.out).write_text(json.dumps(out,separators=(',',':'))+'\n');print(d,seed,[(k,round(v['irregular-256']['exact'],3)) for k,v in E.items()],flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--domain',required=True);p.add_argument('--seed',type=int,required=True);p.add_argument('--out',required=True);main(p.parse_args())
