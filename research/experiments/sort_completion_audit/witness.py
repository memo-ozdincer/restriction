from pathlib import Path
import itertools,json
from audit import Oracle
o=Oracle(6)
source=Path(__file__).with_name('partial6d4.json')
rows=json.loads(source.read_text())['mixed_profile_gates_windows']['pair']
a,b=(set(row['outputs']) for row in rows)
common=a&b
bad,good=(next(iter(s-common)) for s in (a,b))
mask=o.candidates(common)
core=o.core(a)[0]
result=dict(private=[bad,good],alone_counts=[o.candidates([v]).bit_count() for v in (bad,good)],
    common=sorted(common), common_counts=mask.bit_count(), core=core,
    each_weight_bad_counts=[o.candidates([x for x in a if x.bit_count()==w]).bit_count() for w in range(7)],
    each_weight_good_counts=[o.candidates([x for x in b if x.bit_count()==w]).bit_count() for w in range(7)],
    common_witnesses=[])
while mask:
    bit=mask & -mask
    result['common_witnesses'].append(dict(layers=o.witness(bit), good=bool(o.mask[good]&bit),bad=bool(o.mask[bad]&bit)))
    mask^=bit
source.with_name('witness.json').write_text(json.dumps(result,indent=2)+'\n')
print({k:v for k,v in result.items() if k!='common_witnesses'})
