import gzip,json,collections
from pathlib import Path
P=Path(__file__).parent;d=json.load(gzip.open(P/'results.json.gz','rt'))
out={}
for r in d:
    for k,modes in r['results'].items():
        winners=sorted((v,j) for j,v in enumerate(r['scores']) if v is not None)[:int(k)];win={j for _,j in winners}
        for m,q in modes.items():
            seen=set(q['trace']);complete=[];pending=[]
            for j,req in enumerate(r['req']):
                req={int(a):v for a,v in req.items()};res=next(a for a in req if r['actions'][a][0]=='residual')
                if res in seen and not r['valid'][j]:continue
                lb=r['lower'][j]+sum(r['deltas'][a]*v for a,v in req.items() if a in seen)
                if set(req)<=seen:
                    assert lb==r['scores'][j];complete.append((lb,j))
                else:pending.append((lb,j))
            assert sorted(complete)[:int(k)]==winners
            assert all(z>=winners[-1] for z in pending)
            if m.startswith('oracle'):assert q['status']==0
            assert len(seen)==q['actions']
for k in ('1','8'):
    out[k]={}
    for mode in ('outer','residual','shared','oracle_time','oracle_count'):
        a=[r['results'][k][mode] for r in d]
        out[k][mode]={m:sum(v[m] for v in a) for m in ('proxy','actions','chunks','residuals','logical')}
    out[k]['best_online_per_root_proxy']=sum(min(r['results'][k][m]['proxy'] for m in ('outer','residual','shared')) for r in d)
out['raw_chunks']=sum(r['raw_chunks'] for r in d);out['unique_chunks']=sum(r['exhaustive']['chunks'] for r in d)
out['roots']=len(d);out['exhaustive_cache_proxy']=sum(r['exhaustive']['proxy'] for r in d);print(json.dumps(out,indent=2));(P/'summary.json').write_text(json.dumps(out,indent=2))
