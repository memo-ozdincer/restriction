import argparse, collections, hashlib, json, statistics
from pathlib import Path
p=Path(__file__).resolve().parent
raw=json.loads((p/'all400.json').read_text())
manifest=json.loads((p/'manifest.json').read_text())
D=collections.defaultdict(dict)
for r in raw['results']:
    D[r['arm']][r['seed']]=r['rows']
assert len(raw['results'])==len(manifest)==76
for arm,seed,path in manifest:
    item=next(r for r in raw['results'] if (r['arm'],r['seed'])==(arm,seed))
    assert item['sha256']==hashlib.sha256((p.parent/path).read_bytes()).hexdigest()
    assert len(D[arm][seed])==400
ref={r['root']:(r['pair'],r['split'],r['representative'],r['words']) for r in D['ordinary'][42]}
assert len(ref)==400
historical=ref[340520][0]
result={}
def agg(rows):
    return dict(n=len(rows),success=statistics.mean(x['win'] for x in rows),entry=statistics.mean(x['entry'] for x in rows),reliable=statistics.mean(x['win']>=.5 for x in rows),conditional=sum(x['win'] for x in rows)/max(sum(x['entry'] for x in rows),1e-300))
for arm,seeds in D.items():
    assert len(seeds)==4
    for rows in seeds.values():
        assert {r['root']:(r['pair'],r['split'],r['representative'],r['words']) for r in rows}==ref
        assert all(0<=r['win']<=r['entry']+1e-12<=1+2e-12 for r in rows)
    allrows=[r for rows in seeds.values() for r in rows]
    test=[r for r in allrows if r['split']=='test']
    nonrep=[r for r in test if not r['representative']]
    baseline='ordinary-extra' if arm in ('peer-matched','peer-available','own-matched') else 'ordinary'
    paired=[]
    for s,rows in sorted(seeds.items()):
        q=[r for r in rows if r['split']=='test' and not r['representative']]
        base={r['root']:r for r in D[baseline][s]}
        delta=[r['win']-base[r['root']]['win'] for r in q]
        paired.append(dict(seed=s,**agg(q),baseline=agg([base[r['root']] for r in q]),delta=statistics.mean(delta),improved=sum(x>1e-8 for x in delta),worsened=sum(x<-1e-8 for x in delta)))
    result[arm]=dict(all=agg(allrows),test=agg(test),nonrep=agg(nonrep),excluding_historical_group=agg([r for r in test if r['pair']!=historical]),groups={g:agg([r for r in test if r['pair']==g]) for g in sorted({r['pair'] for r in test})},paired_nonrep=paired)
(p/'summary.json').write_text(json.dumps(dict(graph_sha256=raw['graph_sha256'],historical_group=historical,results=result),indent=2))
