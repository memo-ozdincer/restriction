from collections import defaultdict
import json
from pathlib import Path
here=Path(__file__).resolve().parent
cases=json.loads((here.parent/'test.json').read_text())
def analyze():
    out={}
    for f in sorted((here/'results').glob('eval-*.jsonl')):
        rows=[json.loads(l) for l in f.read_text().splitlines()]
        assert len(rows)==len(cases)*18*3
        out[f.name]={}
        for vis in ('full','sealed','blind'):
            out[f.name][vis]={}
            for new in (False,True):
                sub=[r for r in rows if r['visibility']==vis and (r['add']==2)==new]
                pairs=defaultdict(list)
                suites=defaultdict(list)
                for r in sub:
                    suites[r['id'],r['version']].append(r['correct'])
                    if r['var'] in cases[r['id']]['changed']:
                        pairs[r['id'],r['var'],r['add']].append(r)
                out[f.name][vis]['new' if new else 'native']=dict(slots=sum(r['correct'] for r in sub),
                     pairs=sum(all(r['correct'] for r in p) for p in pairs.values()),
                     different=sum(p[0]['top']!=p[1]['top'] for p in pairs.values()),
                     all_queries=sum(all(s) for s in suites.values()))
    return out
if __name__=='__main__':
    summary=analyze()
    (here/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    for f,vs in summary.items():print(f,[(v,x['native']['pairs'],x['new']['pairs'],x['native']['slots']) for v,x in vs.items()])
