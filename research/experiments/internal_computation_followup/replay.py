"""Reload final policies and re-run the principal follow-up evaluation panels."""
import importlib.util,sys,json
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent
def load(folder,file,name):
    spec=importlib.util.spec_from_file_location(name,root.parent/folder/file)
    mod=importlib.util.module_from_spec(spec);sys.modules[name]=mod;spec.loader.exec_module(mod)
    return mod
def records(folder):
    return [(f,json.loads(f.read_text())) for f in sorted((root/'results'/folder/'results').glob('*.json')) if f.name!='summary.json']
def main():
    out={}; issues=[]; delta=0.; n=0
    base=load('internal_replan_followup','base.py','base')
    train=load('internal_replan_followup','train.py','replan_train')
    for f,r in records('internal_replan_followup'):
        w={k:np.array(v,'f') for k,v in r['weights'].items()}
        for section,stress in [('after',False),('stress',True)]:
            banks=train.banks(r['config']['eval_n'],stress)
            for name,tick in [('longer',6),('deeper',6),('long',18)]:
                a=base.evaluate(w,banks[name],tick);b=r[section]['ordinary'][name][str(tick)]
                diff=abs(a['exact_mean_success']-b['exact_mean_success']);delta=max(delta,diff);n+=1
                if a['wins']!=b['wins'] or diff>1e-6:issues.append((f.name,section,name,tick,a,b))
            for old in (6,12):
                a=train.revision(w,banks['long'],old,18);b=r[section]['revision']['long'][f'{old}-18-changed']
                diff=abs(a['exact_success']-b['exact_success']);delta=max(delta,diff);n+=1
                if a['wins']!=b['wins'] or diff>1e-6:issues.append((f.name,section,old,a,b))
    out['replan']={'checked':n,'max_probability_diff':delta,'discrepancies':issues}
    c=load('internal_snapshot_exposure','corridor.py','corridor'); issues=[];delta=0.;n=0
    for f,r in records('internal_snapshot_exposure'):
        w={k:np.array(v,'f') for k,v in r['weights'].items()}
        m=r['config']['eval_n']
        banks={'same':c.bank(90001,m,2,1,2),'longer':c.bank(90002,m,2,2,3),'long':c.bank(90003,m,2,4,6),'deeper':c.bank(90004,m,3,1,2)}
        for name,tick in [('same',6),('longer',6),('deeper',6),('longer',18),('long',18)]:
            a=c.evaluate(w,banks[name],tick);b=r['eval'][name][str(tick)]
            diff=abs(a['exact_mean_success']-b['exact_mean_success']);delta=max(delta,diff);n+=1
            if a['wins']!=b['wins'] or diff>1e-6:issues.append((f.name,name,tick,a,b))
    out['snapshot']={'checked':n,'max_probability_diff':delta,'discrepancies':issues}
    h=load('internal_history_balanced','run.py','history_balanced');issues=[];n=0
    for f,r in records('internal_history_balanced'):
        with np.load(f.with_suffix('.npz')) as data:w={k:data[k] for k in data.files}
        a=h.evaluate(w,r['view'],r['seed']+100000,r['checkpoints'][-1]['evaluation']['heldout']['episodes'])
        b=r['checkpoints'][-1]['evaluation']
        for split in ('fresh_train','heldout'):
            n+=1
            if a[split]['trial_hits']!=b[split]['trial_hits']:issues.append((f.name,split,a[split]['trial_hits'],b[split]['trial_hits']))
    out['history']={'checked':n,'discrepancies':issues}
    (root/'replay.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({k:{'checked':v['checked'],'discrepancies':len(v['discrepancies'])} for k,v in out.items()}))
if __name__=='__main__':main()
