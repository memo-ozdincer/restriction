"""Derive compact trajectories/event audit from checksummed job records.
Usage: python compact_analysis.py /tmp/fragility-acquisition-2981114/results
Full JSON for all 24; NPZ for six event-bearing runs (or all).
"""
import argparse,collections,hashlib,json
from pathlib import Path
import numpy as np
def main(p):
    rows=[];events=[]
    for f in sorted(p.glob('*.json')):
        if f.name=='summary.json':continue
        r=json.loads(f.read_text())
        rows.append({k:r[k] for k in ('config','fork_hash','source_sha256','trajectory_sha256','task_hash','dense','episodes','history','fresh','counts','final_hash','historical_max_weight_diff')})
        # preserve compact timecourse with every diagnostic point and actual
        # optimizer motion counts, reduced repeated evaluator metadata.
        rows[-1]['history']=[{'step':z['step'],'native6':z['evaluation']['native6']['exact_mean_success'],
            'long18':z['evaluation']['long18']['exact_mean_success'],'long32':z['evaluation']['long32']['exact_mean_success'],
            'counts':{k:v for k,v in z['counts'].items() if k in ('nonzero_gradient','zero_gradient','optimizer_calls','zero_gradient_motion','zero_gradient_still','nonzero_gradient_motion','nonzero_gradient_still','wins','attempts')},
            'drift':z['drift'],'path_length':z['path_length']} for z in r['history']]
        if not r['episodes']['entries']:continue
        zpath=f.with_suffix('.npz');assert hashlib.sha256(zpath.read_bytes()).hexdigest()==r['trajectory_sha256']
        with np.load(zpath) as z:
            W,M,V,C=(z[k] for k in ('weights','m','v','clock'))
            def typ(i):
                if C[i]==C[i-1]:return 'skipped'
                if r['config']['optimizer']=='current':return 'zero' if not np.any(M[i]) else 'nonzero'
                return 'zero' if np.array_equal(M[i],.9*M[i-1]) and np.array_equal(V[i],.999*V[i-1]) else 'nonzero'
            ty=collections.Counter(typ(i) for i in range(1,len(W)))
            assert ty['zero']+ty['skipped']==r['counts']['zero_gradient'] and ty['nonzero']==r['counts']['nonzero_gradient']
            ev={}
            for key in ('entries','losses'):
                ev[key]=[{'step':s,'gradient_class':typ(s-100),'l2_move':float(np.linalg.norm(W[s-100]-W[s-101]))}
                         for s in r['episodes'][key] if s>100]
            events.append({'run':f.stem,'counts':dict(ty),'transition_counts':{k:dict(collections.Counter(z['gradient_class'] for z in v)) for k,v in ev.items()},'events':ev})
    assert len(rows)==24
    root=Path(__file__).resolve().parent
    (root/'compact_curves.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')
    (root/'event_updates.json').write_text(json.dumps(events,indent=2)+'\n')
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('path',type=Path);main(a.parse_args().path)
