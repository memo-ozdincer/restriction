import json, hashlib, statistics
from pathlib import Path
from graph import replay, length
p=Path(__file__).resolve().parent
prior=p.parent/'ac_gateway_mechanism/peer_results'
bank=json.loads((p.parent/'ac_barriers/results/bank.json').read_text())
tasks={t['root']:t for t in bank['tasks']}
audit=json.loads((p.parent/'ac_gateway_council/summary.json').read_text())['results']
full=json.loads((p.parent/'ac_gateway_council/all400.json').read_text())
counts={'win':0,'fail':0,'moves':0}
summary={}
for mode in ['own-matched','peer-matched']:
    rows=[]
    for seed in range(42,46):
        r=json.loads((p/'results'/f'seed{seed}-{mode}.json').read_text())
        old=json.loads((prior/f'seed{seed}-{mode}.json').read_text())
        assert r['fork']==old['fork'] and r['logs'][:6]==old['logs'][:6]
        assert r['totals']['padded_slots']==old['totals']['padded_slots']
        assert r['source_padded']==old['source_padded']
        for stage in ['switch_evaluation','evaluation']:
            for q in r[stage]:
                for typ in ['win','fail']:
                    if typ+'_example' not in q:continue
                    root=tuple(w.encode() for w in tasks[q['root']]['words'])
                    path=q[typ+'_example']
                    end=replay(root,path,11)
                    assert (length(end)==2 and end[0].lower()!=end[1].lower())==(typ=='win')
                    counts[typ]+=1;counts['moves']+=len(path)
        base=next(z for z in full['results'] if z['seed']==seed and z['arm']==mode)
        def avg(rs,kind='success',exclude=False):
            return statistics.mean(q[kind] for q in rs if q['split']=='test' and not q['representative'] and (not exclude or q.get('group',q.get('pair'))!=8))
        def sampled(stage):
            return {l:sum(q['won'] for q in r[stage] if q['split']=='test' and q['label']==l) for l in ['barrier','control','moderate']}
        rows.append(dict(seed=seed,switch=sampled('switch_evaluation'),final=sampled('evaluation'),persistent={l:sum(q['won'] for q in old['evaluation'] if q['split']=='test' and q['label']==l) for l in ['barrier','control','moderate']},switch_success=avg(r['switch_full400']),final_success=avg(r['full400']),persistent_success=avg(base['rows'],'win'),switch_entry=avg(r['switch_full400'],'entry'),final_entry=avg(r['full400'],'entry'),persistent_entry=avg(base['rows'],'entry'),switch_excl=avg(r['switch_full400'],exclude=True),final_excl=avg(r['full400'],exclude=True),persistent_excl=avg(base['rows'],'win',True)))
    summary[mode]=rows
for k,v in summary.items():
    print(k)
    for stage in ['switch','final','persistent']:
        print(stage,{l:sum(r[stage][l] for r in v) for l in ['barrier','control','moderate']},'nonrep',statistics.mean(r[stage+'_success'] for r in v),'entry',statistics.mean(r[stage+'_entry'] for r in v),'exclude historical',statistics.mean(r[stage+'_excl'] for r in v))
print('independent stored path replay',counts)
(p/'summary.json').write_text(json.dumps(dict(results=summary,replay=counts),indent=2))
