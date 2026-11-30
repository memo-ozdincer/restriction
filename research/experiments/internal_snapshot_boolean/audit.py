"""Paired controls and native regime/extrapolation summary."""
from pathlib import Path
import json,sys
import numpy as np
import run
MODES=run.MODES
def main(folder):
    p=Path(folder);rs={(m,s):json.loads((p/f'{m}-{s}.json').read_text()) for m in MODES for s in range(42,46)}
    for seed in range(42,46):
        rows=[rs[m,seed] for m in MODES]
        for k in ('initial_hash','fork_hash','train_task_sha256'):
            assert len({r[k] for r in rows})==1,k
        for k in ('attempts','ticks','node_ticks'):
            assert len({r['training_counts'][k] for r in rows})==1,k
        assert rs['same',seed]['pre_switch_hash']==rs['same-switch',seed]['pre_switch_hash']
        assert rs['fixed',seed]['training_counts']['reused_uses']==0
        assert rs['independent',seed]['training_counts']['reused_uses']==0
        assert rs['same',seed]['training_counts']['reused_uses']>0
    print('Paired task, common fork, pre-switch and exact compute verified')
    result={}
    for split,t in (('same',6),('deeper',6),('deeper',12),('deep',18),('skew',18),('xor_short',6),('xor_skew',18)):
        key=f'{split}{t}';result[key]={}
        print(key)
        for m in MODES:
            es=[rs[m,s]['eval'][split][str(t)] for s in range(42,46)]
            vals=[e['exact_mean_success'] for e in es]
            result[key][m]={'mean_exact':float(np.mean(vals)),'per_seed':vals,'wins':sum(e['wins'] for e in es),'total':sum(e['total'] for e in es)}
            print(m,f'{100*np.mean(vals):.2f}%', [round(100*x,2) for x in vals])
    (p/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main(sys.argv[1])
