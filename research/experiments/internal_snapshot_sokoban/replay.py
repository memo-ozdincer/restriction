"""Reload existing policies; independent native verifier and offline first-push audit."""
from pathlib import Path
import argparse,json,concurrent.futures as cf
import numpy as np
import base,run

def first_mass(P,bank,ticks,labels):
    x,m,c,v,aa=base.setup(bank,[(b[2],b[3]) for b in bank])
    p,_=base.forward(P,x,m,c,v,ticks,'fixed',np.random.default_rng(902))
    fl,sl=labels
    return {'feasible_mass':float((p*fl).sum(1).mean()),'shortest_mass':float((p*sl).sum(1).mean())}

def labels(banks):
    ls={}
    for name,bank in banks.items():
        feasible=np.zeros((len(bank),8),bool);short=np.zeros_like(feasible)
        for i,(floor,goals,b,p,k) in enumerate(bank):
            for j,a in enumerate(base.actions(floor,b,p)):
                bp,pp=base.push(b,a)
                d=base.dist(floor,bp,pp,goals,base.H-1)
                feasible[i,j]=d is not None;short[i,j]=d==k-1
            assert short[i].any()
        ls[name]=(feasible,short)
    return ls

def score(args):
    name,r,evals,fresh,flabels=args;P={k:np.array(v,'f') for k,v in r['weights'].items()};issues=[]
    for split,bs in evals.items():
        for ti in (6,12,18,32):
            pred=base.rollout(P,bs,4,ti,'fixed',np.random.default_rng(901),np.random.default_rng(902),False)
            a=[int(pred.sum()),len(pred)];b=r['results'][split][str(ti)]
            if a!=b:issues.append([name,split,ti,a,b])
    diagnostic={}
    for split,bs in fresh.items():
        diagnostic[split]={}
        for ti in (6,18):
            pred=base.rollout(P,bs,4,ti,'fixed',np.random.default_rng(913),np.random.default_rng(914),False)
            diagnostic[split][str(ti)]={'hits':int(pred.sum()),'total':len(pred),**first_mass(P,bs,ti,flabels[split])}
    return name,issues,diagnostic

def main(src,dest,workers):
    data={}
    for path in sorted(Path(src).glob('*-4[2-5].json')):data[path.stem]=json.loads(path.read_text())
    assert len(data)==16
    train,old=base.banks(64)
    exclude=train+[b for bs in old.values() for b in bs]
    fresh={'long1':base.bank(30451,64,1,4,6,exclude),'long2':base.bank(30452,64,2,4,6,exclude)}
    flabels=labels(fresh);items=[(n,r,old,fresh,flabels) for n,r in data.items()];issues=[];diag={}
    with cf.ProcessPoolExecutor(max_workers=workers) as pool:
        for name,i,d in pool.map(score,items):
            issues+=i;diag[name]=d
    result={'checked':256,'discrepancies':issues,'fresh_eval':diag,'fresh_bank_seeds':[30451,30452],
            'fresh_action_seed':913,'fresh_noise_seed':914}
    Path(dest).write_text(json.dumps(result,indent=2)+'\n')
    print('replayed',256,'issues',len(issues))
    for split in fresh:
        for ti in (6,18):
            print(split,ti)
            for m in run.MODES:
                vals=[diag[f'{m}-{s}'][split][str(ti)] for s in range(42,46)]
                print(m,'hits',sum(v['hits'] for v in vals), 'per seed',[v['hits'] for v in vals],
                      'feasible',round(100*np.mean([v['feasible_mass'] for v in vals]),2),
                      'shortest',round(100*np.mean([v['shortest_mass'] for v in vals]),2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('output');p.add_argument('--workers',type=int,default=4);a=p.parse_args();main(a.source,a.output,a.workers)
