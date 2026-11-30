"""Independent native word replay of all archived example paths."""
import json,hashlib
from pathlib import Path
import train
r=train.r
out=Path(__file__).resolve().parent/'results'
b=json.loads((out/'bank.json').read_text())
prev=json.loads((out.parent.parent/'ac_barriers/results/bank.json').read_text())
assert b['transition_sha256']==prev['transition_sha256'] and b['tasks']==prev['tasks']
roots={t['root']:tuple(w.encode() for w in t['words']) for t in b['tasks']}
def solved(st):
    return r.length(st)==2 and st[0].lower()!=st[1].lower()
cert=win=fail=moves=0
for t in b['tasks']:
    assert solved(r.replay(roots[t['root']],t['path'],b['cap']));cert+=1
for seed in (42,43,44,45):
    d=json.loads((out/f'seed{seed}.json').read_text());assert all(a['fork']==d['fork'] for a in d['arms'].values())
    for arm,a in d['arms'].items():
        for field in ('switch_eval','evaluation'):
            for row in a[field]:
                for typ in ('win','fail'):
                    k=typ+'_example'
                    if k not in row:continue
                    path=row[k]
                    assert len(path)<=d['H']
                    end=r.replay(roots[row['root']],path,b['cap'])
                    assert solved(end)==(typ=='win')
                    if typ=='win':win+=1
                    else:fail+=1
                    moves+=len(path)
    for arm,a in d['arms'].items():
        t=a['totals']
        assert t['padded_slots']==d['post']*d['H']*256
        assert t['active_calls']==sum(t[f'temp{k}_slots'] for k in (1,2,4))
        assert t['replay_moves']<=t['active_calls']
print({'certificate_paths':cert,'win_examples':win,'fail_examples':fail,'independent_moves':moves,'all_padded_and_temperature_counters':'pass'})
