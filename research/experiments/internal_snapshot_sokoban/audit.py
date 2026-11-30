import json,sys
from pathlib import Path
import numpy as np
import run
def main(folder):
    p=Path(folder); rs={(m,s):json.loads((p/f'{m}-{s}.json').read_text()) for m in run.MODES for s in range(42,46)}
    for s in range(42,46):
        rows=[rs[m,s] for m in run.MODES]
        for k in ('initial_hash','fork_hash','batch_sequence_hash','train_sha256'):
            assert len({r[k] for r in rows})==1,k
        for k in ('attempts','ticks','node_ticks','first_donor_uses'):
            assert len({r['training_counts'][k] for r in rows})==1,k
        assert len({json.dumps(r['eval_sha256'],sort_keys=True) for r in rows})==1
        assert rs['same',s]['switch_hash']==rs['same-switch',s]['switch_hash']
        assert all(rs[m,s]['training_counts']['first_donor_reused']==0 for m in ('fixed','independent'))
        assert rs['same',s]['training_counts']['first_donor_reused']>0
    print('matched paired provenance, fork, switch, padded recurrent compute')
    summary={}
    for name in ('same1','same2','long1','long2'):
        for ti in ('6','12','18','32'):
            key=f'{name}-{ti}';summary[key]={}
            for m in run.MODES:
                vals=[rs[m,s]['results'][name][ti] for s in range(42,46)]
                summary[key][m]={'hits':sum(z[0] for z in vals),'total':sum(z[1] for z in vals),'per_seed':vals}
            print(key,{m:round(100*d['hits']/d['total'],2) for m,d in summary[key].items()})
    (p/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
if __name__=='__main__':main(sys.argv[1])
