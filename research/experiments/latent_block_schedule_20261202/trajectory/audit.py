"""Storage, independent NumPy pointer replay and selected named replay."""
import sys,json,hashlib,os
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent.parent;sys.path.insert(0,str(ROOT));import audit as p
A=p.a;sys.path.insert(0,str(Path(__file__).parent));import named_run as nr
checks=0;diff=[];md=0
for path in sorted((ROOT/'trajectory/results/pointer').glob('*.json')):
 d=json.loads(path.read_text());ws=A.load_pt(path.with_suffix('.pt'));ref=json.loads((ROOT/'followup_ref'/path.name).read_text());assert d['hashes']['t600']==ref['weights']['hard'];assert d['hashes']['mean4']==ref['weights']['temporal_average'];assert d['counts']==ref['cts']['hard'];assert d['selected']==max(d['native_selection'],key=d['native_selection'].get)
 for name,w in ws.items():
  assert A.digest(w)==d['hashes'][name]
  for n,h,kind in ((8,4,'random'),(16,15,'long')):
   x,y=p.bank(n,h,kind,512,3);z=p.calc(w,h,'rotate0',x,y);r=d['eval'][name][f'{n}-{h}-{kind}'];assert z['bank_sha256']==r['bank_sha256'];md=max(md,abs(z['expected']-r['expected']));checks+=1
   if any(z[k]!=r[k] for k in ('correct','all_steps','traj')):diff.append(dict(file=path.name,variant=name,bank=f'{n}-{h}',obs=z,ref=r))
named=[]
for path in sorted((ROOT/'trajectory/results/named').glob('*.json')):
 d=json.loads(path.read_text());f=json.loads((ROOT/'trajectory/named_inputs'/f"{d['domain']}-{d['seed']}-fixed.json").read_text());n=json.loads((ROOT/'trajectory/named_inputs'/f"{d['domain']}-{d['seed']}-noise30.json").read_text());assert d['weights']['t1200']==f['weights'];assert d['weights']['noise']==n['weights'];assert d['fork']==f['fork']==n['fork']
 for k in ('attempts','wins','mixed','forward_node_ticks','backward_node_ticks'):assert sum(z[k] for z in d['counts'])==f['counts'][k]
 for mode in ('t1200','mean4','noise'):
  w={k:np.asarray(v,'f') for k,v in d['weights'][mode].items()};re=nr.ev(d['domain'],w);dest=d['eval'][mode];mdiff=max(abs(re[bank]['exact']-dest[bank]['exact']) for bank in re);mi=[(bank,k,re[bank][k],dest[bank][k]) for bank in re for k in ('greedy','all_gate_exact') if re[bank][k]!=dest[bank][k]];named.append(dict(file=path.name,mode=mode,maxdiff=mdiff,integer_mismatches=mi))
print(json.dumps(dict(pointer_records=6,pointer_panels=checks,pointer_max_expected_difference=md,pointer_integer_mismatches=diff,named_records=12,named_replayed_variants=len(named),named=named),indent=2))
