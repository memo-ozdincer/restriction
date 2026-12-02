import argparse,time,json
from pathlib import Path
import numpy as np
import torch
import run

def main(a):
    torch.set_num_threads(1);torch.set_num_interop_threads(1);t=time.time()
    torch.manual_seed(a.seed);m=run.Model('static');opt=torch.optim.Adam(m.parameters(),lr=.003)
    init=run.digest(m,opt);cnt=run.counters();dr,ar,pr=run.train_rng(a.seed)
    for i in range(1,run.FORK+1):
        h=1 if i<=800 else int(dr.integers(1,5))
        objective='rl_noise' if a.mode=='all' or i>800 else 'rl'
        run.update(m,opt,objective,h,dr,ar,pr,cnt)
        if i in (400,800,1200,1600,2000):
            e=run.evaluate(m,False)
            print(a.seed,a.mode,i,[round(v['correct']/v['N'],3) for v in e.values()],flush=True)
    ev=run.evaluate(m)
    qualify=all(ev[f'8-{h}-random']['correct']/ev[f'8-{h}-random']['N']>=.9 for h in (1,2,3,4))
    p=Path(a.out);p.parent.mkdir(exist_ok=True,parents=True)
    torch.save(m.state_dict(),p.with_suffix('.pt'))
    run.save_json(p,dict(arch='static',source='rl',mode=a.mode,seed=a.seed,init=init,params=sum(p.numel() for p in m.parameters()),
        qualified=qualify,eval=ev,counts=run.seal(cnt),seconds=time.time()-t,final=run.digest(m),torch=torch.__version__))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--seed',type=int,required=True);p.add_argument('--mode',choices=('all','after800'),required=True);p.add_argument('--out',required=True);main(p.parse_args())
