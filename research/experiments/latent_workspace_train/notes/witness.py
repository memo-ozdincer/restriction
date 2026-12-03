"""First two-program live-query transitions in either direction."""
from pathlib import Path
import gzip,json
from collections import defaultdict
P=Path(__file__).resolve().parent
d=json.load(gzip.open(P/'raw.json.gz'))
cases={r['id']:r for r in json.loads((P.parent/'test.json').read_text())}
notes={(r['case'],r['version']):r['text'] for r in d['notes']}
by=defaultdict(dict)
for r in d['rows']:
    by[r['case'],r['var'],r['add']].setdefault(r['arm'],{})[r['version']]=r
w={}
for (c,var,add),arms in sorted(by.items()):
    if not arms['source'][0]['changed']:continue
    s=arms['source'];n=arms['note']
    a=all(s[v]['correct'] for v in (0,1));b=all(n[v]['correct'] for v in (0,1))
    if a==b:continue
    key=('native' if add<2 else 'heldout')+('_note_only' if b else '_source_only')
    if key not in w:
        w[key]=dict(case=c,var=var,add=add,programs=cases[c]['programs'],
                    native=[s[v]['top'] for v in (0,1)],note=[n[v]['top'] for v in (0,1)],
                    true_values=[n[v]['label'] for v in (0,1)],notes=[notes[c,v] for v in (0,1)])
(P/'witnesses.json').write_text(json.dumps(w,indent=2)+'\n')
