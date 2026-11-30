"""Frozen dose response and natural-state-support test."""
import argparse,json
from pathlib import Path
import numpy as np
import audit, corridor
from portable_pulse import BANKS,hidden_deltas,unit

DOSES=(0.01,.1,.3,.5,1,2,3,4,5.8,7)
TICKS=(12,18)
def main(directory,out):
    D=audit.setup(corridor.bank(*BANKS['donor']))
    S=audit.setup(corridor.bank(*BANKS['recipient']))
    result={'banks':{'donor':BANKS['donor'],'recipient':BANKS['recipient']},'doses':DOSES,'models':{}}
    for mode in audit.MODES:
        for seed in audit.SEEDS:
            key=f'{mode}-{seed}'
            w=json.loads((Path(directory)/f'{key}.json').read_text())['weights']
            P={k:np.array(v,dtype='f') for k,v in w.items()}
            donors,_=hidden_deltas(P,D,18);norms=np.linalg.norm(donors,axis=1)
            good=norms>1e-4
            if good.sum()<2: result['models'][key]={'nonzero_donors':int(good.sum())};continue
            mean=unit(unit(donors[good]).mean(0))
            _,base=hidden_deltas(P,S,18);r=np.arange(len(base));cut=S['cut'][r,S['correct']]
            panels={}
            for dose in DOSES:
                h=base.copy();h[r,cut]+=dose*mean
                panels[str(dose)]={}
                for clip in (False,True):
                    z=h.copy()
                    if clip:z[r,cut]=np.clip(z[r,cut],-1,1)
                    dist=audit.recurrence(P,S,S['xnone'],max(TICKS),z)
                    panels[str(dose)][str(clip)]={'act':{str(t):audit.score(P,S,dist[t]) for t in TICKS},
                        'actual_norm':float(np.mean(np.linalg.norm(z[r,cut]-base[r,cut],axis=1))),
                        'out_of_range_fraction':float((abs(z[r,cut])>1).mean())}
            result['models'][key]={'nonzero_donors':int(good.sum()),'median_norm':float(np.median(norms[good])),'panels':panels}
            print(key,'clipped12',[(k,round(v['True']['act']['12']['prob'],3)) for k,v in panels.items()],flush=True)
    Path(out).write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('directory');p.add_argument('--out',default=str(Path(__file__).with_name('dose.json')));a=p.parse_args();main(a.directory,a.out)
