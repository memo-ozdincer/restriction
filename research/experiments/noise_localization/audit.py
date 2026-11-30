import argparse,json
from pathlib import Path
import statistics as s
import numpy as np
import base,run

def main():
    p=argparse.ArgumentParser();p.add_argument('directory');p.add_argument('--partial',action='store_true');a=p.parse_args()
    rows=[json.loads(f.read_text()) for f in sorted(Path(a.directory).glob('*.json')) if f.name!='summary.json']
    seeds=sorted({r['config']['seed'] for r in rows})
    groups={};out={}
    for r in rows:groups.setdefault(r['config']['seed'],[]).append(r)
    if not a.partial:assert len(rows)==len(run.MODES)*4 and seeds==[42,43,44,45]
    for seed,rr in groups.items():
        assert len({r['fork_hash'] for r in rr})==1
        for k in ('attempts','active_forward','padded_forward','active_backward','padded_backward'):
            assert len({r['counts'][k] for r in rr})==1
    for mode in sorted({r['config']['mode'] for r in rows}):
        rr=[r for r in rows if r['config']['mode']==mode]
        info={split:{t:s.mean(r['eval'][split][t]['exact_mean_success'] for r in rr) for t in ('3','6','9','12','18','24','32','48')} for split in rr[0]['eval']}
        for split,tt in info.items():tt['mean_12_to_48']=s.mean(tt[t] for t in ('12','18','24','32','48'))
        inter=[r['phases']['intervention'] for r in rr]
        out[mode]={'seeds':[r['config']['seed'] for r in rr],'eval':info,'margin_rms':(sum(x['margin_delta2'] for x in inter)/sum(x['margin_samples'] for x in inter))**.5,
                   'outside_fraction':sum(x['outside'] for x in inter)/sum(x['validcount'] for x in inter)}
        print(mode,round(info['longer']['6']*100,1),round(info['longer']['18']*100,1),round(info['longer']['mean_12_to_48']*100,1),round(info['giant']['48']*100,1))
    Path(a.directory,'summary.json').write_text(json.dumps(out,indent=2))
    print('verified paired forks and compute counts',len(rows))
if __name__=='__main__':main()
