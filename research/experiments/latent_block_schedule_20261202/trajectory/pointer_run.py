import sys,copy,json,time,argparse,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'followup'));import run_more as more
import numpy as np,torch
import base,soft_base as sb,run as r
ROOT=Path(__file__).resolve().parent.parent
# Third independent bank. Reuse exact task semantics and independent target oracle.
def banks():return {f'{n}-{h}-{k}':r.bank(n,h,k,512,3) for n,h,k in ((8,1,'random'),(8,2,'random'),(8,3,'random'),(8,4,'random'),(16,7,'long'),(16,11,'long'),(16,15,'long'),(16,11,'random'))}
# fresh rewiring bank rather than outcomes used in prior phase report.
def cfbank(n=16,h=11,N=512):
 rng=np.random.default_rng(2061499);x,f,s=base.tables(rng,N,n,True);z=x.copy();ff=f.copy()
 for i in range(N):
  j,k=rng.choice(n,2,replace=False)+1;z[i,[j,k],base.C:2*base.C]=z[i,[k,j],base.C:2*base.C];a,b=z[i,[j,k],:base.C].argmax(1);ff[i,[a,b]]=ff[i,[b,a]]
 y=base.target(f,s,h);yy=base.target(ff,s,h);mask=y!=yy;assert np.array_equal(base.oracle(x,h),y) and np.array_equal(base.oracle(z,h),yy);return x[mask],y[mask],z[mask],yy[mask]
r.cfbank=cfbank
more.banks=banks

def interp(a,b,t):
 m=copy.deepcopy(a);m.load_state_dict({k:(1-t)*a.state_dict()[k]+t*b.state_dict()[k] for k in m.state_dict()});return m

def main(a):
 ts=time.time();m,o,dr,ar,pr,rec=sb.load(a.seed,'hard');c=base.counters();snap={0:copy.deepcopy(m)}
 for i in range(600):
  h=int(dr.integers(1,5));base.update(m,o,a.obj,h,dr,ar,pr,c)
  if (i+1)%50==0:snap[i+1]=copy.deepcopy(m)
 ref=json.loads((ROOT/'followup_ref'/f'{a.seed}-{a.obj}.json').read_text());assert base.digest(m)==ref['weights']['hard'];assert base.seal(c)==ref['cts']['hard']
 variants={f't{t}':v for t,v in snap.items()}|{'mean4':more.mean_models([snap[t] for t in (150,300,450,600)]),'mean12':more.mean_models([snap[t] for t in range(50,601,50)]),'trailing':more.mean_models([snap[t] for t in (450,500,550,600)])}
 assert base.digest(variants['mean4'])==ref['weights']['temporal_average']
 for t in (.25,.5,.75):variants[f'interp{t}']=interp(snap[0],snap[600],t)
 noval={k:sum(r.score(v,*r.bank(8,h,'random',256,0),None)['correct'] for h in (1,2,3,4)) for k,v in variants.items() if k.startswith('t') and k[1:].isdigit()};sel=max(noval,key=noval.get)
 ev={k:more.scores(v) for k,v in variants.items()};out=dict(seed=a.seed,objective=a.obj,counts=base.seal(c),native_selection=noval,selected=sel,eval=ev,hashes={k:base.digest(v) for k,v in variants.items()},seconds=time.time()-ts,torch=torch.__version__);p=Path(a.out);torch.save({k:v.state_dict() for k,v in variants.items()},p.with_suffix('.pt'));base.save_json(p,out);print(a.seed,a.obj,[(k,v['16-15-long']['correct']) for k,v in ev.items()],flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--seed',type=int,required=True);p.add_argument('--obj',choices=('ce','rl'),required=True);p.add_argument('--out',required=True);a=p.parse_args();torch.set_num_threads(1);torch.set_num_interop_threads(1);main(a)
