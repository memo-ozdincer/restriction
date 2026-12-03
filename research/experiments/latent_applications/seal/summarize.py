import json
from collections import defaultdict
from pathlib import Path

data=json.loads(Path(__file__).with_name('raw.json').read_text())
print('n',len(data['rows']),'slots',set(r['slots'] for r in data['rows']))
for arm in ('native','sealed','last','blind'):
    suites=defaultdict(list)
    for changed in (True,False):
        pairs=[r for r in data['rows'] if (len(set(r['expected']))==2)==changed]
        flags=[[p==str(t) for p,t in zip(r[arm],r['expected'])] for r in pairs]
        print(arm,changed,len(flags),'both',sum(all(z) for z in flags),'correct',sum(sum(z) for z in flags),
              'identical',sum(r[arm][0]==r[arm][1] for r in pairs))
        for r,flag in zip(pairs,flags):
            for i,f in enumerate(flag):
                suites[r['src'],tuple(r['edit']),r['overwrite'],i].append(f)
    print('all four',sum(all(q) for q in suites.values()),len(suites))
