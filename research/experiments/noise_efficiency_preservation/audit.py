import sys,json
from pathlib import Path
import numpy as np
import run
def main(root):
    root=Path(root);d={}
    for m in run.MODES:
        for s in range(3):d[m,s]=json.loads((root/f'{m}-{s}.json').read_text())
    for s in range(3):
        rows=[d[m,s] for m in run.MODES]
        for k in ('initial_hash','initial_rng','source_checkpoint_sha256','optimizer_origin'):
            assert len({r[k] for r in rows})==1
        train=[r for r in rows if r['mode']!='frozen']
        for k in ('task_stream_hash','updates'):assert len({r[k] for r in train})==1
        for k in ('attempts','forward_node_ticks','backward_node_ticks'):
            assert len({r['counts'][k] for r in train})==1
        assert len({r['eval']['256']['512']['random']['bank_sha256'] for r in rows})==1
        ar,sm=d['anchor',s],d['stepmatch',s]
        assert ar['displacement']<=ar['radius']+1e-6
        if sm['unmatched_step_l2']>=1e-3:print('WARNING stepmatch cannot exactly match cumulative path',s,sm['unmatched_step_l2'])
    for mode in run.MODES:
        rows=[d[mode,s] for s in range(3)]
        print(mode,'native4',[round(r['eval']['5-random']['4']['exact'],4) for r in rows],
              'long256',[round(r['eval']['256']['512']['random']['exact'],4) for r in rows],
              'path',[round(r['path'],4) for r in rows],
              'disp',[round(r['displacement'],4) for r in rows])
    print('Paired exact source, RNG, task and budget audits pass.')
if __name__=='__main__':main(sys.argv[1])
