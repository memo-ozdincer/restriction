"""Independent moves and accounting; replay every arm from the raw ordered tours."""
from pathlib import Path
from functools import lru_cache
import gzip,json,math
import numpy as np

here=Path(__file__).parent
ii,jj=np.triu_indices(50,2);use=(ii!=0)|(jj!=49);ii,jj=ii[use],jj[use]
assert len(ii)==1175

def canon(path):
    p=path.index(min(path));w=path[p:]+path[:p]
    return tuple(w) if w[1]<w[-1] else tuple([w[0]]+w[:0:-1])
def replay(xy,initial,rows):
    d=np.array([[math.dist(a,b) for b in xy] for a in xy])
    def cost(t):return sum(d[t[j-1],t[j]] for j in range(len(t)))
    @lru_cache(None)
    def successor(path):
        t=np.array(path);s=np.roll(t,-1)
        gains=d[t[ii],s[ii]]+d[t[jj],s[jj]]-d[t[ii],t[jj]]-d[s[ii],s[jj]]
        best=int(np.argmax(gains))
        if gains[best]<=1e-12:return None
        i,j=ii[best]+1,jj[best]+1
        route=list(path);route[i:j]=reversed(route[i:j]);return canon(route)
    w=[(int(b),arm) for b,items in rows['arms'].items() for arm in items.values()]+[(10**4,rows['full'])]
    for budget,arm in w:
        paths=[canon(t.tolist()) for t in initial];known=set();done=set();best=min(map(cost,paths))
        for j,hit,moved,expected in arm['steps']:
            assert j not in done
            p=paths[j];assert (p in known)==bool(hit)
            known.add(p);q=successor(p)
            assert (q is not None)==bool(moved)
            if q is not None:paths[j]=q
            else:done.add(j)
            assert abs(cost(paths[j])-expected)<1e-8
            best=min(best,expected)
        assert len(known)==arm['scans']<=budget
        assert sorted(arm['route'])==list(range(50))
        assert abs(cost(arm['route'])-best)<1e-8 and abs(best-arm['cost'])<1e-8
        if budget==10**4:assert len(done)==8

summary={}
for panel in ['uniform','clustered','diagnostic']:
    run=json.load(gzip.open(here/(panel+'.json.gz')))
    bank=np.load(here/(panel+'.npz'));rows=run['rows']
    for xy,raw,row in zip(bank['xy'],bank['raw'],rows):replay(xy,raw,row)
    full=np.array([r['full']['cost'] for r in rows]); panel_data=dict(full=full.mean(),full_scans=np.mean([r['full']['scans'] for r in rows]),budgets={})
    for b,items in rows[0]['arms'].items():
        bdata={}
        raw=np.array([r['arms'][b]['raw_complete']['cost'] for r in rows])
        for arm in items:
            v=np.array([r['arms'][b][arm]['cost'] for r in rows])
            bdata[arm]=dict(mean=v.mean(),scans=sum(r['arms'][b][arm]['scans'] for r in rows),seconds=sum(r['arms'][b][arm]['seconds'] for r in rows),
                            wins=int(sum(v<raw-1e-6)),ties=int(sum(abs(v-raw)<=1e-6)),losses=int(sum(v>raw+1e-6)),hits=int(sum(v<=full+1e-6)))
        panel_data['budgets'][b]=bdata
    summary[panel]=panel_data
    print(panel,'full',panel_data['full'],panel_data['full_scans'],[(k,round(v['mean'],5),v['wins'],v['losses'],v['hits'],v['scans']) for k,v in panel_data['budgets']['16'].items()])
(here/'summary.json').write_text(json.dumps(summary,indent=1)+'\n')
