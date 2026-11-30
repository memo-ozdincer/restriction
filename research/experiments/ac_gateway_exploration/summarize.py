"""Compact paired counts and exact audit; verify released checkpoint baseline."""
import json, argparse
from pathlib import Path
from collections import defaultdict
import numpy as np
ARMS=('ordinary','constant','episode','step')
LABELS=('barrier','control','moderate')
def agg(rows,label):
    rr=[r for r in rows if r['split']=='test' and r['label']==label]
    return [sum(r[x] for r in rr) for x in ('won','n','escaped','hit11','calls')]
def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,default=Path('results'));a=p.parse_args();out=a.out
    historical=Path(__file__).resolve().parent.parent/'ac_barriers'/'results'
    x=[json.loads((out/f'seed{s}.json').read_text()) for s in (42,43,44,45)]
    summary={'sampled':{},'baseline_compare':[],'exact':{}}
    for rec in x:
        s=rec['seed'];prev=json.loads((historical/f'seed{s}.json').read_text())
        assert all(q['fork']==rec['fork'] for q in rec['arms'].values())
        compare=dict(seed=s,fork_equal=rec['fork']==prev['fork'],final_equal=rec['arms']['ordinary']['final_digest']==prev['arms']['ordinary']['final_digest'])
        for stage in ('common','ordinary'):
            with np.load(out/f'seed{s}-{stage}.npz') as z,np.load(historical/f'seed{s}-{stage}.npz') as w:
                errs=[float(np.max(np.abs(z[k]-w[k]))) for k in z.files]
                compare[stage+'_max_weight_diff']=max(errs)
        compare['ordinary_heldout_counts_equal']=all(agg(rec['arms']['ordinary']['evaluation'],l)[:4]==agg(prev['arms']['ordinary']['evaluation'],l)[:4] for l in LABELS)
        print(compare);summary['baseline_compare'].append(compare)
    for arm in ARMS:
        stage_out={}
        for stage,field in [('switch','switch_eval'),('final','evaluation')]:
            sums={l:np.sum([agg(r['arms'][arm][field],l) for r in x],axis=0).tolist() for l in LABELS}
            print(arm,stage,sums)
            stage_out[stage]=dict(counts=sums,seeds=[{l:agg(r['arms'][arm][field],l) for l in LABELS} for r in x])
        stage_out['learn']=dict(totals={k:sum(r['arms'][arm]['totals'][k] for r in x) for k in x[0]['arms'][arm]['totals']},seeds=[r['arms'][arm]['totals'] for r in x]);summary['sampled'][arm]=stage_out
    d=json.loads((out/'dp_audit.json').read_text())
    for rec in d:
        k=f'{rec["stage"]}_{rec["arm"]}_T{rec["temperature"]}'
        summary['exact'].setdefault(k,[]).append(rec)
    for k,recs in summary['exact'].items():
        print(k, {l: [round(float(np.mean([r['success'] for q in recs for r in q['rows'] if r['label']==l])),6),round(float(np.mean([r['entry'] for q in recs for r in q['rows'] if r['label']==l])),6)] for l in LABELS})
    (out/'summary.json').write_text(json.dumps(summary,indent=2))
if __name__=='__main__':main()
