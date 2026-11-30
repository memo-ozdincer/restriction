"""Outcome-driven frozen cross-board representation probe; no training."""
import argparse, json
from pathlib import Path
import numpy as np
import audit, corridor

BANKS={
    'donor':(88111,128,2,4,6),
    'recipient':(88112,128,2,4,6),
    'recipient-deeper':(88113,128,3,3,4),
}
TICKS=(3,6,12,18)

def hidden_deltas(P,S,ticks):
    r=np.arange(len(S['x']))
    cut=S['cut'][r,S['correct']]
    tr=audit.recurrence(P,S,S['x'],ticks)[-1]
    nt=audit.recurrence(P,S,S['xnone'],ticks)[-1]
    return tr[r,cut]-nt[r,cut],nt

def unit(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-12)

def run_model(P,banks):
    donors,_=hidden_deltas(P,banks['donor'],18)
    norms=np.linalg.norm(donors,axis=1)
    valid=norms>1e-4
    if valid.sum()<2:return {'insufficient_nonzero_donors':int(valid.sum())}
    uu=unit(donors[valid]);mean=unit(uu.mean(axis=0))
    _,sv,vh=np.linalg.svd(uu,full_matrices=False)
    axis=vh[0];axis*=np.sign(axis@mean)
    rng=np.random.default_rng(88114)
    out={'donor_nonzero':int(valid.sum()),'direction_cos_mean':float((uu@mean).mean()),'rank1_energy':float(sv[0]**2/(sv**2).sum()),'median_norm':float(np.median(norms[valid])),'results':{}}
    for name,S in banks.items():
        if name=='donor':continue
        delta,baseline=hidden_deltas(P,S,18);n=np.linalg.norm(delta,axis=1)[:,None]
        x=unit(delta);r=np.arange(len(n));true=S['cut'][r,S['correct']];other=S['cut'][r,1-S['correct']]
        projection=(x@axis)[:,None]*axis;res=x-projection
        noise=unit(rng.normal(size=x.shape).astype('f'))
        cross=uu[rng.integers(len(uu),size=len(n))]
        pulses={
            'native':delta,'cross_board':cross*n,'mean':mean*n,'mean_fixed_dose':np.broadcast_to(mean*np.median(norms[valid]),x.shape),
            'shared_dose_mean':np.broadcast_to(mean*5.8,x.shape),'shared_dose_noise':noise*5.8,
            'axis':projection*n,'residual_matched':unit(res)*n,'random':noise*n,'negative_mean':-mean*n,'none':np.zeros_like(delta),
        }
        panel={}
        for pn,pul in pulses.items():
            # Every arm has no goal input; use only one vertex.
            panel[pn]={}
            for loc,inds in [('true',true),('other',other)]:
                h=baseline.copy();h[r,inds]+=pul
                states=audit.recurrence(P,S,S['xnone'],max(TICKS),h)
                panel[pn][loc]={str(t):audit.score(P,S,states[t]) for t in TICKS}
        out['results'][name]=panel
    return out

def main(directory,out):
    banks={k:audit.setup(corridor.bank(*v)) for k,v in BANKS.items()}
    keys=tuple(f'{m}-{s}' for m in audit.MODES for s in audit.SEEDS)
    result={'banks':BANKS,'rng':88114,'models':{}}
    for key in keys:
        row=json.loads((Path(directory)/f'{key}.json').read_text())
        P={k:np.array(v,dtype='f') for k,v in row['weights'].items()}
        result['models'][key]=run_model(P,banks)
        print(key,result['models'][key].get('rank1_energy'),flush=True)
    Path(out).write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('directory');p.add_argument('--out',default=str(Path(__file__).with_name('portable_pulse.json')));a=p.parse_args();main(a.directory,a.out)
