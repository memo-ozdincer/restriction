#!/usr/bin/env python3
import json, pathlib, collections, argparse
a=argparse.ArgumentParser()
a.add_argument('--prior',type=pathlib.Path,required=True)
a.add_argument('--results',type=pathlib.Path,required=True)
a.add_argument('--arms',nargs='+',default=['ordinary','std','positive','episode'])
args=a.parse_args(); d=args.results; prior=args.prior
arms=args.arms
states={}
oldjson=json.loads((prior/'bank.json').read_text())
bj=json.loads((d/'bank.json').read_text())
assert oldjson['tasks']==bj['tasks']
assert oldjson['transition_sha256']==bj['transition_sha256']
record={'comparison':[],'seed_results':[], 'per_root':[],'aggregates':{}}
for seed in [42,43,44,45]:
    x=json.loads((d/f'seed{seed}.json').read_text())
    old=json.loads((prior/f'seed{seed}.json').read_text())
    for k in ['initial','middle','common','common_log','fork']:
        assert x[k]==old[k],(seed,k)
    for arm in ('branch','branch-full-norm'):
        assert x['arms'][arm+'-switch']['log']==old['arms'][arm]['log'][:6],(seed,arm)
        assert x['arms'][arm+'-then-ordinary']['fork']==x['arms'][arm+'-switch']['final_digest'],(seed,arm)
    record['comparison'].append({'seed':seed,'exact_common_and_first600_logs_for_both_arms':True})
    for arm in arms:
        q=x['arms'][arm]
        counters=q['totals']
        u={}
        for row in q['evaluation']:
            k=row['split']+'_'+row['label']
            c=u.setdefault(k,collections.Counter())
            c.update({v:row[v] for v in ['won','n','hit11','escaped','calls','replay_moves']})
            if row['split']=='test':
                record['per_root'].append(dict(seed=seed,arm=arm,**row))
        out=record['aggregates'].setdefault(arm,{})
        for k,c in u.items():
            out.setdefault(k,collections.Counter()).update(c)
        record['seed_results'].append({'seed':seed,'arm':arm,'summary':u,'train':counters})
(d/'summary.json').write_text(json.dumps(record,indent=2))
for arm,tab in record['aggregates'].items():
    print(arm)
    for k in ['train_barrier','train_control','train_moderate','test_barrier','test_control','test_moderate']:
        x=tab[k];print('  ',k,x['won'],x['n'],'entry',x['escaped'])
for r in record['seed_results']:
    x=r['summary']['test_barrier'];print(r['seed'],r['arm'],x['won'],x['n'],x['escaped'])
