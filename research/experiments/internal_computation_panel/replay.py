"""Re-evaluate retrieved final weights without any training or intervention."""
from pathlib import Path
import importlib.util, sys, json, statistics
import numpy as np

root=Path(__file__).resolve().parent
def load(name):
    spec=importlib.util.spec_from_file_location(name,root.parent/name/'run.py')
    mod=importlib.util.module_from_spec(spec)
    sys.modules[name]=mod
    spec.loader.exec_module(mod)
    return mod

def records(name):
    p=root/'results'/name/'results'
    return [(f,json.loads(f.read_text())) for f in sorted(p.glob('*.json')) if f.name!='summary.json']

def main():
    results={}
    corridor=load('internal_compute_puzzle'); rows=records('internal_compute_puzzle')
    assert len(rows)==44
    discrepancies=[]; maxdiff=0.; checked=0
    for f,r in rows:
        w={k:np.array(v,dtype='f') for k,v in r['weights'].items()}
        n=r['config']['eval_n']
        banks={'same':corridor.bank(90001,n,2,1,2),'longer':corridor.bank(90002,n,2,2,3),
               'long':corridor.bank(90003,n,2,4,6),'deeper':corridor.bank(90004,n,3,1,2),
               'imbalanced':corridor.bank(90005,n,2,2,6,True)}
        for name,bank in banks.items():
            for tick in (6,12,18):
                a=corridor.evaluate(w,bank,tick); b=r['eval'][name][str(tick)]
                delta=abs(a['exact_mean_success']-b['exact_mean_success'])
                maxdiff=max(maxdiff,delta)
                if a['wins']!=b['wins'] or delta>1e-6:
                    discrepancies.append((f.name,name,tick,a,b))
                checked+=1
    results['corridor']={'checked':checked,'max_exact_probability_diff':maxdiff,'discrepancies':discrepancies}
    history=load('internal_history_alchemy'); rows=records('internal_history_alchemy')
    assert len(rows)==16
    discrepancies=[]
    for f,r in rows:
        with np.load(f.with_suffix('.npz')) as data: w={k:data[k] for k in data.files}
        a=history.evaluate(w,r['view'],r['seed']+100000,r['checkpoints'][-1]['evaluation']['heldout']['episodes'])
        b=r['checkpoints'][-1]['evaluation']
        for split in ('fresh_train','heldout'):
            if a[split]['trial_hits']!=b[split]['trial_hits']:
                discrepancies.append((f.name,split,a[split]['trial_hits'],b[split]['trial_hits']))
    results['history']={'checked':len(rows)*2,'discrepancies':discrepancies}
    latent=load('internal_latent_branch'); rows=records('internal_latent_branch')
    assert len(rows)==16
    discrepancies=[]; checked=0
    for f,r in rows:
        w={k:np.array(v,dtype='f') for k,v in r['weights'].items()}
        c=r['config']
        for key,b in r['final_evaluation'].items():
            fields=key.split('-'); mode=fields[0]; tick=int(fields[1]); sigma=c['sigma'] if len(fields)>2 else 0.
            a=latent.evaluate(w,mode,tick,c['seed']+90000,c['eval_n'],sigma)
            for split in b:
                if a[split]['hits']!=b[split]['hits'] or a[split]['graph_hash']!=b[split]['graph_hash']:
                    discrepancies.append((f.name,key,split,a[split]['hits'],b[split]['hits']))
                checked+=1
    results['latent']={'checked':checked,'discrepancies':discrepancies}
    (root/'replay.json').write_text(json.dumps(results,indent=2)+'\n')
    print(json.dumps({k:{'checked':v['checked'],'discrepancies':len(v['discrepancies'])} for k,v in results.items()}))
if __name__=='__main__':main()
