"""Replay acquisition models and confirm exact matched streams/budgets."""
import json,sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from audit import audit_one

def main():
    files=sorted((ROOT/'acquisition/results').glob('acq-*.json'))
    assert len(files)==6
    for p in files:
        z=json.loads(p.read_text())
        b=json.loads((ROOT/'results'/f"prefix-static-{z['seed']}-rl.json").read_text())
        assert z['init']==b['init'] and z['params']==b['params']
        for k in ('updates','attempts','data_digest','noise_digest','action_digest','node_ticks','attention_pair_ticks'):
            assert z['counts'][k]==b['counts'][k],(p,k)
        assert z['counts']['attempts']==z['counts']['updates']*192
    with ProcessPoolExecutor(4) as pool:out=list(pool.map(audit_one,files))
    print(json.dumps(dict(records=len(files),panel_replays=sum(v['panels'] for v in out),
         max_probability_difference=max(v['max_probability_difference'] for v in out),
         mismatches=[v for v in out if v['mismatches']]),indent=2))
if __name__=='__main__':main()
