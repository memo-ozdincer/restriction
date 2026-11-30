"""Frozen marker audit for baseline and all screen crossing endpoints, not only high states."""
import argparse,json
from pathlib import Path
import numpy as np
import run,extract,replay

def main(a):
    cross=json.loads(Path(a.replay).read_text())['crossings']
    S={k:run.audit.setup(run.c.bank(*v)) for k,v in run.t.BANKS.items()}
    meta=json.loads((Path(a.reference)/'metadata.json').read_text());out=[]
    for z in cross:
        name,u=z['name'],z['update'];i=extract.UPDATES.index(u)
        with np.load(Path(a.reference)/f'{name}.npz') as d:
            P,m,v=[{k:d[f'{kind}_{k}'][i] for k in extract.KEYS} for kind in ('P','m','v')]
        for h,rec in z['endpoints'].items():
            Q=replay.coast(P,m,v,u,int(h),meta[name]['config']['lr']);mark=run.mark(Q,S)
            out.append({'name':name,'update':u,'horizon':int(h),'screen':rec['screen'],'fresh':rec['fresh']['exact_mean_success'],'mark':mark})
    Path(a.out).write_text(json.dumps(out,indent=2)+'\n')
    print(len(out),'states',sum(z['mark']['signature'] for z in out),'signatures')
    print([z for z in out if z['mark']['signature']])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--reference',required=True);p.add_argument('--replay',required=True);p.add_argument('--out',required=True);main(p.parse_args())
