"""CPU-only local replay of all new final weights; no training."""
from __future__ import annotations
import argparse,hashlib,json,platform
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import base,prior_train as prior,replication as rep,run

def check(f):
    r=json.loads(f.read_text());P={k:np.array(v,'f') for k,v in r['weights'].items()}
    n=r['config']['eval_n'];count=0;root=[]
    mismatches=[];maxdiff=0.
    for name,stress in [('main',False),('stress',True)]:
        b=prior.banks(n,stress);tr=rep.root_traces(P,b['long'])
        for context,trace in zip(('fresh','stale6'),tr):
            new=rep.metrics(trace);new['late']=rep.late_metrics(trace);old=r[name][context]
            dd=float(np.max(np.abs(np.array(new['mean_correct_by_tick'])-old['mean_correct_by_tick'])))
            diff=abs(new['late']['persistent_fraction']-old['late']['persistent_fraction'])
            root.append({'bank':name,'context':context,'max_mean_trace_difference':dd,'old_fraction':old['late']['persistent_fraction'],
                         'replayed_fraction':new['late']['persistent_fraction'],'difference':diff,
                         'old_late_crossings':old['late']['mean_hysteresis_crossings'],'new_late_crossings':new['late']['mean_hysteresis_crossings']})
        for k,boards in b.items():
            for t in (6,12,18):
                new=base.evaluate(P,boards,t);old=r[name]['episodes'][k][str(t)]
                dd=abs(new['exact_mean_success']-old['exact_mean_success']);maxdiff=max(dd,maxdiff)
                if new['wins']!=old['wins'] or dd>1e-6:
                    mismatches.append({'bank':name,'split':k,'tick':t,'replayed':new,'archived':old,'probability_difference':dd})
                count+=1
    return dict(file=f.name,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),mode=r['config']['mode'],seed=r['seed'],
                episode_panels=count,episode_mismatches=mismatches,max_episode_exact_probability_difference=maxdiff,root=root)
def main():
    p=argparse.ArgumentParser();p.add_argument('--results',type=Path,default=Path(__file__).parent/'results')
    p.add_argument('--out',type=Path,default=Path(__file__).parent/'replay.json');p.add_argument('--workers',type=int,default=4);a=p.parse_args()
    files=sorted(a.results.glob('var_*.json'));assert len(files)==16
    with ProcessPoolExecutor(max_workers=a.workers) as ex: rows=list(ex.map(check,files))
    out=dict(numpy=np.__version__,platform=platform.platform(),rows=rows,episode_panels=sum(r['episode_panels'] for r in rows),
             episode_mismatches=sum(len(r['episode_mismatches']) for r in rows),
             max_episode_exact_probability_difference=max(r['max_episode_exact_probability_difference'] for r in rows),
             root_panels=sum(len(r['root']) for r in rows),
             root_fraction_mismatches=sum(x['difference']!=0 for r in rows for x in r['root']),
             max_root_trace_diff=max(x['max_mean_trace_difference'] for r in rows for x in r['root']))
    a.out.write_text(json.dumps(out,indent=2)+'\n')
    print({k:v for k,v in out.items() if k!='rows'})
if __name__=='__main__':main()
