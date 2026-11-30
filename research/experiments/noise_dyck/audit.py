import argparse, json
from pathlib import Path
import numpy as np
import run
def main(p):
 rows=[json.loads(f.read_text()) for f in sorted(Path(p).glob('*.json')) if f.name!='summary.json']; assert len(rows)==16
 groups={}
 summary={}
 dif=0.
 for r in rows:
  groups.setdefault(r['seed'],[]).append(r)
  w={k:np.array(v,'f') for k,v in r['weights'].items()}
  for key,vals in r['eval'].items():
   width,kind=key.split('-');width=int(width)
   a=run.ev(w,width,kind,list(map(int,vals)),r['config']['eval_n'],90000+width+1000*('balanced','deep','prefix').index(kind))
   for t,v in a.items():
    assert vals[t]['sampled']==v['sampled'] and vals[t]['greedy']==v['greedy']
    dif=max(dif,abs(vals[t]['exact']-v['exact']))
    assert abs(vals[t]['exact']-v['exact'])<1e-6
 for seed,rs in groups.items():
  assert len(rs)==4 and len({r['fork_hash'] for r in rs})==1 and len({r['initial_hash'] for r in rs})==1
  for key in ('attempts','forward_ticks','backward_ticks','node_ticks'):
   assert len({r['counts'][key] for r in rs})==1
 for mode in run.MODES:
  rs=[r for r in rows if r['mode']==mode];summary[mode]={}
  for key,vals in rs[0]['eval'].items():
   summary[mode][key]={t:float(np.mean([r['eval'][key][t]['exact'] for r in rs])) for t in vals}
  print(mode,{k:round(v[str(2*int(k.split('-')[0])+2)],3) for k,v in summary[mode].items() if k.startswith(('10-','16-','32-','64-'))})
 print('verified paired budgets and replay',len(rows),'max probability diff',dif)
 (Path(p)/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('results');main(a.parse_args().results)
