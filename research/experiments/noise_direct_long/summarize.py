"""Independent replay and compact comparison to already archived short-noise reference."""
import argparse,hashlib,json,statistics
from pathlib import Path
import numpy as np
import run,base
ROOT=Path(__file__).resolve().parent
SRC=ROOT.parent/'noise_generalization_panel/results/noise_direct_long'
REF=ROOT.parent/'noise_addition_selected'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def aggregate(vals):
 return dict(exact_mean=float(statistics.mean(v['exact'] for v in vals)),exact_per_policy=[v['exact'] for v in vals],sampled=sum(v['sampled'] for v in vals),greedy=sum(v['greedy'] for v in vals),n=sum(v['n'] for v in vals),bit_mean=float(statistics.mean(v['bit'] if 'bit' in v else v['mean_bit_accuracy'] for v in vals)))
def main(a):
 p=Path(a.path);records=p/'results';stage=json.loads((ROOT/'budgets.json').read_text());screen=json.loads((records/'screen.json').read_text())
 for line in (p/'results.sha256').read_text().splitlines():
  h,f=line.split(None,1);assert sha(p/f.strip())==h
 frozen=json.loads((REF/'frozen_long_width.json').read_text())['rows']
 reference=[];w,m,v,info=run.load();init=base.hash_state(w,m,v)
 for j in range(3):
  r=REF/'results'/f'noise30-{j}.json';assert sha(r)==stage[str(j)]['source_sha256']
  data=json.loads(r.read_text());long={z['width']:z for z in frozen if z['policy']==f'noise30-{j}'}
  assert data['initial_hash']==init
  for l in long.values():assert l['source_sha256']==sha(r)
  reference.append(dict(counts=data['counts'],eval={str(width):data['eval'][f'{width}-random'][str(t)] if width<64 else long[width]['eval'][str(t)]['random'] for width,t in ((5,6),(8,12),(16,32),(32,64),(64,128),(256,512))}))
 cells=(('5',6),('8',12),('16',32),('32',64),('64',128),('256',512))
 maxdiff=0.;checks=0;rows={};counts_source={}
 for mode in run.MODES[:-1]+(('direct256x10',) if screen['run256'] else ()):
  ds=[]
  for j in range(3):
   f=records/f'{mode}-{j}.json';d=json.loads(f.read_text());assert d['initial_hash']==init
   expected=run.schedule(mode,d['budget']);assert expected==d['plan']
   c=d['counts'];expected_ft=sum(24*16*(z+1)*2*z for z in expected)
   assert c['forward_node_ticks']==c['backward_node_ticks']==expected_ft
   assert c['attempts']==24*16*len(expected)
   assert c['nonzero']<=len(expected)
   assert d['reference_budget']==stage[str(j)]
   ww={k:np.array(z,'f') for k,z in d['weights'].items()}
   for width,t in cells:
    orig=d['eval'][width][str(t)];n=orig['n'];seed=97000+int(width) if int(width)<64 else 98000+int(width)
    replay=run.evalit(ww,int(width),[t],n,seed)[str(t)]
    assert replay['sampled']==orig['sampled'] and replay['greedy']==orig['greedy'],(mode,j,width,replay,orig)
    maxdiff=max(maxdiff,abs(replay['exact']-orig['exact']));assert abs(replay['exact']-orig['exact'])<1e-6
    checks+=1
   ds.append(d)
  counts={k:sum(x['counts'][k] for x in ds) for k in ds[0]['counts']}
  counts['updates']=sum(len(x['plan']) for x in ds);counts['groups']=24*counts['updates']
  counts['budget_ratio']=(counts['forward_node_ticks']+counts['backward_node_ticks'])/sum(stage[str(i)]['node_ticks'] for i in range(3))
  rows[mode]=dict(counts=counts,eval={width:aggregate([z['eval'][width][str(t)] for z in ds]) for width,t in cells},
   per_policy_counts=[dict(stream=j,updates=len(z['plan']),**z['counts']) for j,z in enumerate(ds)])
 countref={k:sum(q['counts'][k] for q in reference) for k in reference[0]['counts']}
 rows['short_noise30']=dict(counts=countref,eval={width:aggregate([z['eval'][width] for z in reference]) for width,t in cells})
 out=dict(screen=screen,verified_panels=checks,max_replay_difference=maxdiff,source_checkpoint_hash=init,rows=rows)
 Path(a.out).write_text(json.dumps(out,indent=2)+'\n')
 print('verified',checks,'maxdiff',maxdiff)
 for mode,r in rows.items():
  c=r['counts'];print(mode,'counts',c,'eval',{k:(round(v['exact_mean']*100,5),v['sampled'],v['n']) for k,v in r['eval'].items()})
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--path',default=str(SRC));p.add_argument('--out',default=str(ROOT/'result_summary.json'));main(p.parse_args())
