"""Independent Euclidean verifier and paired selection diagnostics."""
import gzip,json,math,sys
from pathlib import Path
import numpy as np

here=Path(__file__).resolve().parent
def inspect(name):
    data=np.load(here/(name+'.npz'))
    run=json.load(gzip.open(here/(name+'.json.gz'),'rt'))
    summaries={}
    def stats(values):
        return dict(mean=float(np.mean(values)),median=float(np.median(values)))
    contrasts={}
    vals={}
    for k in ['8','50','400','nearest8']:
        table=np.array([r[k] for r in run['rows']])
        prior,after=table[:,:,0],table[:,:,1]; mins=prior.min(axis=1)
        rawidx=prior.argmin(axis=1)
        pick=np.argmin(after,axis=1);best=after.min(axis=1); finalist=after[np.arange(len(table)),rawidx]
        rawties=prior<=mins[:,None]+1e-6
        genuine=(np.where(rawties,after,np.inf).min(axis=1)>best+1e-6)
        summaries[k]=dict(raw=stats(mins),finalist=stats(finalist),all=stats(best),strict_raw_inversions=int(sum(genuine)),unique_refined=int(np.sum(best<finalist-1e-6)),local_moves=stats(table[:,:,2]),worst_raw_excess_of_best=float(np.max(np.min(np.where(after<=best[:,None]+1e-6,prior,np.inf),axis=1)-mins)))
        vals[k]=(mins,finalist,best)
        for i,xy in enumerate(data['xy']):
            tours=data['fixed'+k][i]
            assert np.all(np.sort(tours,axis=1)==np.arange(50))
            d=np.array([[math.dist(a,b) for b in xy] for a in xy])
            assert np.max(abs(d[tours,np.roll(tours,-1,axis=1)].sum(axis=1)-after[i]))<1e-8
            # All unique terminal tours have no strictly improving 2-opt move.
            for tour in np.unique(tours,axis=0):
                t=tour.astype(int); nxt=np.roll(t,-1)
                gain=d[t,nxt][:,None]+d[t,nxt][None,:]-d[t[:,None],t]-d[nxt[:,None],nxt]
                idx=np.triu_indices(len(t),2)
                assert max(gain[idx]) < 2e-11
        if k=='8':
            x=max(range(len(table)),key=lambda i:finalist[i]-best[i]);summaries[k]['example']=dict(root=x,raw=prior[x].tolist(),after=after[x].tolist())
    eight=vals['8'][2]
    for key,other in [('50_finalist',vals['50'][1]),('400_finalist',vals['400'][1]),('50_raw',vals['50'][0]),('400_raw',vals['400'][0]),('400_all',vals['400'][2]),('nearest8',vals['nearest8'][2]),('lkh',np.array([r['lkh'] for r in run['rows']]))]:
        contrasts[key]=dict(mean_other=float(np.mean(other)),mean_eight_minus_other=float(np.mean(eight-other)),win=int(sum(eight<other-1e-6)),tie=int(sum(abs(eight-other)<=1e-6)),loss=int(sum(eight>other+1e-6)))
    eq=np.all(data['raw8']==data['raw50'][:,:8],axis=2)
    aug_eq=np.all(data['raw50']==data['raw400'][:,:50],axis=2)
    out=dict(cases=len(eight),panel=name,methods=summaries,contrasts=contrasts,raw_prefix_identical_8_50=int(eq.sum()),raw_prefix_identical_50_400=int(aug_eq.sum()),neural_seconds=run['timing'],repair_seconds={k:np.array([r[k] for r in run['rows']])[:,:,3].sum() for k in vals},lkh_seconds=sum(r['lkh_s'] for r in run['rows']))
    (here/(name+'_summary.json')).write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k!='methods'},indent=1));print(summaries['8'])
if __name__=='__main__':inspect(sys.argv[1])
