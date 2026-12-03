"""Prove the smallest remaining contradictory set, preserving proper-subset witnesses."""
from audit import Oracle
from collections import Counter
from pathlib import Path
import gzip,itertools,json

folder=Path(__file__).resolve().parent
summary={}
for n in (6,8):
    o=Oracle(n)
    report=json.loads((folder/f'audit{n}.json').read_text())
    lookup={int(i):x for i,x in report['cores'].items()}
    corrected={}
    with gzip.open(folder.parent/'sort_completion_probe'/f'panel{n}.jsonl.gz','rt') as f:
        for line in f:
            r=json.loads(line)
            original=lookup.get(r['id'])
            if original is None or original['minimum']:
                continue
            core=original['words']
            candidates=sorted(set(r['outputs'])-o.target)
            for k in range(4,len(core)):
                found=next((s for s in itertools.combinations(candidates,k) if not o.candidates(s)),None)
                if found is not None:
                    core=list(found)
                    break
            original.update(words=core,minimum=True,
                one_removed=[o.witness(o.candidates(set(core)-{x})) for x in core])
            corrected[r['id']]=original
    (folder/f'final{n}.json').write_text(json.dumps(corrected,separators=(',',':'))+'\n')
    summary[n]=dict(Counter(len(c['words']) for c in lookup.values()))
(folder/'minimum_sizes.json').write_text(json.dumps(summary,indent=2)+'\n')

o=Oracle(6)
words=sorted(set(range(64))-o.target)
census={}
for size in (1,2,3):
    total=bad=0
    example=None
    for subset in itertools.combinations(words,size):
        total+=1
        if not o.candidates(subset):
            bad+=1
            if example is None:
                example=subset
    census[size]=dict(total=total,unsortable=bad,example=example)
(folder/'all6.json').write_text(json.dumps(census,indent=2)+'\n')
