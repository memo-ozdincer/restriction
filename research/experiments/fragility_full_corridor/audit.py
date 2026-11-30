"""Independently reload endpoints and compare all paired budgets/fragility."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
import run
import corridor as c
def main(a):
    p=Path(a.results);records={(d['mode'],d['seed']):d for f in p.glob('*.json') if f.name!='summary.json' for d in [json.loads(f.read_text())]}
    seeds=sorted({s for _,s in records});modes=run.MODES;checks=0;maxdiff=0.
    for s in seeds:
        rows=[records[m,s] for m in modes]
        assert len({r['common_fork'] for r in rows})==len({r['reference_budget'] for r in rows})==1
        cap=rows[0]['reference_budget']
        for r in rows:
            co=r['counts'];cfg=r['config'];m=r['mode']
            work=co['forward_node_ticks']+co['backward_node_ticks']
            assert co['forward_node_ticks']==co['backward_node_ticks']
            assert co['attempts']==co['updates']*cfg['batch']*cfg['groups']
            if m.startswith('short'):assert work==cap
            elif m.endswith('budget'):assert work<=cap
            elif m.endswith('attempts'):assert co['updates']==cfg['updates']
            bs=run.banks(cfg['eval_n'])
            for weights,ev in [(r['endpoint_weights'],r['endpoint_eval'])]+[(z['weights'],z['records'][-1]['eval']) for z in r['fragility'].values()]:
                P={k:np.asarray(v,'f') for k,v in weights.items()}
                for name,t in [('short',6),('long',18),('giant',32)]:
                    check=c.evaluate(P,bs[name],t);old=ev[name][str(t)]
                    diff=abs(check['exact_mean_success']-old['exact_mean_success'])
                    assert check['wins']==old['wins'] and diff<2e-6,(m,s,name,diff)
                    checks+=1;maxdiff=max(maxdiff,diff)
            assert r['fragility']['coast']['records'][-1]['attempts']==0
    summary={}
    for mode in modes:
        rr=[records[mode,s] for s in seeds]
        vals=lambda r,name,t:r['endpoint_eval'][name][str(t)]['exact_mean_success']
        stats={'seeds':seeds,'qualified':[r['seed'] for r in rr if r['qualified']],
               'updates':[r['counts']['updates'] for r in rr],
               'compute_ratio':[(r['counts']['forward_node_ticks']+r['counts']['backward_node_ticks'])/r['reference_budget'] for r in rr],
               'short6':[vals(r,'short',6) for r in rr],'long18':[vals(r,'long',18) for r in rr],
               'giant32':[vals(r,'giant',32) for r in rr],'giant64':[vals(r,'giant',64) for r in rr]}
        for branch in ('retain','reset','coast'):
            stats[branch+'_long18']=[r['fragility'][branch]['records'][-1]['eval']['long']['18']['exact_mean_success'] for r in rr]
        summary[mode]=stats
        print(mode,'qualified',stats['qualified'],'compute',np.round(stats['compute_ratio'],3),
              'short6',np.round(stats['short6'],3),'long18',np.round(stats['long18'],3),'giant32',np.round(stats['giant32'],3),
              'retain',np.round(stats['retain_long18'],3),flush=True)
    (p/'summary.json').write_text(json.dumps(dict(replayed_panels=checks,max_probability_diff=maxdiff,summary=summary),indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('results');main(p.parse_args())
