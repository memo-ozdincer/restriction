"""Fixed, evenly spaced capture portfolios versus same-compute final repeats."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import argparse,json
import numpy as np
import run
ROOT=Path(__file__).resolve().parent
KS=(3,5,21)
def one(f):
    d=json.loads(f.read_text());caps=d['captures'];assert len(caps)==21
    vals={}
    for label in ('long18','giant32'):
        spec=run.OOD[label];bank=run.Bank(spec[:-1]);tick=spec[-1]
        pp=np.stack([bank.score(run.weights(cap),(tick,))[tick][0] for cap in caps])
        x={}
        for k in KS:
            ii=np.rint(np.linspace(0,len(caps)-1,k)).astype(int)
            assert len(set(ii))==k
            port=1-np.prod(1-pp[ii],axis=0);final=1-(1-pp[-1])**k
            x[str(k)]={'portfolio':float(port.mean()),'final_repeat':float(final.mean()),
                       'paired_improvement':float((port-final).mean()),'updates':[caps[i]['update'] for i in ii],
                       'inference_node_ticks_per_test':k*tick*bank.padded_nodes}
        vals[label]=x
    cfg=d['config'];return f.stem,dict(seed=cfg['seed'],mode=cfg['mode'],offset=cfg.get('select_offset',0),eval=vals)
def main(a):
    with ProcessPoolExecutor(max_workers=a.workers) as p:rr=dict(p.map(one,run.files(a.source)))
    cohorts={'development':[r for r in rr.values() if r['seed']<=45 and not r['offset']],
             'confirmation':[r for r in rr.values() if r['seed']>=46 and not r['offset']],
             'offsets':[r for r in rr.values() if r['offset']]}
    summary={}
    for label,rows in cohorts.items():
        summary[label]={}
        for bank in ('long18','giant32'):
            summary[label][bank]={k:{m:float(np.mean([r['eval'][bank][k][m] for r in rows])) for m in ('portfolio','final_repeat','paired_improvement')} for k in map(str,KS)}
    (ROOT/'portfolio.json').write_text(json.dumps(dict(runs=rr,summary=summary),indent=2)+'\n');print(json.dumps(summary,indent=2),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',default=str(run.SOURCE));p.add_argument('--workers',type=int,default=6);main(p.parse_args())
