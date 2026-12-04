"""Independent packed replay and locked gate; no training or tuning."""
from pathlib import Path
import numpy as np,itertools,json,sys,csv
p,src=map(Path,sys.argv[1:]);d=np.load(src/'train.npz');ev=np.load(src/'eval.npz');T=d['T'];packed=d['packed'];forbid=np.zeros(len(T),bool);forbid[d['forbid']]=True;goal=int(d['goal']);acts=list(itertools.permutations(range(4),2))
runs={}
for f in sorted((p/'results').glob('*/report.json')):
 a=json.loads(f.read_text());raw=np.load(f.parent/'raw.npz');ac=raw['actions'];S,B,G,H=ac.shape;rootsets={};hitseq={};logical=0
 assert a['physical_proposals']==S*B*G
 for i in range(S):
  rr=raw['roots'][i];b=raw['budgets'][i];row=a['history'][i];assert np.array_equal(rr,row['roots']) and np.array_equal(b,row['budgets']);assert not forbid[rr].any()
  cur=np.repeat(rr,G);done=np.zeros(B*G,bool);valid=np.ones(B*G,bool);seq=ac[i].reshape(B*G,H);limits=np.repeat(b,G)
  for h in range(H):
   ix=np.flatnonzero((h<limits)&~done);assert np.array_equal(ix,np.flatnonzero(seq[:,h]>=0));old=cur[ix];aa=seq[ix,h];z=packed[old].astype(np.uint16);want=z.copy()
   for k,(u,v) in enumerate(acts):
    sl=aa==k;want[sl]^=((z[sl]>>(4*u))&15)<<(4*v)
   nxt=T[old,aa];assert np.array_equal(packed[nxt],want);valid[ix]&=~forbid[nxt];done[ix]|=nxt==goal;cur[ix]=nxt;logical+=len(ix)
  ss=done.reshape(B,G);vv=valid.reshape(B,G);assert np.array_equal(ss,raw['success'][i]) and np.array_equal(vv,raw['valid'][i]);assert np.array_equal((ss&vv).sum(1),row['valid_success']) and np.array_equal(vv.sum(1),row['valid'])
  for j,r in enumerate(rr[:8]):
   for seq0 in ac[i,j,ss[j]&vv[j]]:
    rootsets.setdefault(int(r),i+1);hitseq.setdefault(int(r),set()).add(tuple(int(x) for x in seq0 if x>=0))
 assert logical==sum(x['logical'] for x in a['history'])
 m=a['metrics']['160'];base=a['metrics']['0'];q=np.array(m['test']['per_root_q'])
 runs[f.parent.name]=dict(mode=a['mode'],seed=a['seed'],rare_q=m['test']['mean'],broad_q=m['all']['mean'],eligible=m['all']['mean']>=base['all']['mean']-.02,greedy=m['test']['greedy_exact'],q90=m['test']['q90'],pass32=float(np.mean(1-(1-q)**32)),per_root_q=q.tolist(),hard_hit_roots=len(rootsets),hard_unique_paths=sum(map(len,hitseq.values())),roots_first_hit=rootsets,hard_hit_proposals=sum(sum(x['valid_success'][:8]) for x in a['history']),easy_hit_proposals=sum(sum(x['valid_success'][8:]) for x in a['history']),invalid=int(raw['valid'].size-raw['valid'].sum()),logical=logical,actual_backward_rows=a['backward_rows'],updates=a['updates'],delta_path=sum(x['actual_delta'] for x in a['history']),net_delta=a['history'][-1]['net_displacement'],timeline={k:{'rare':z['test']['mean'],'broad':z['all']['mean']} for k,z in a['metrics'].items()},wall=a['wall'])
assert len(runs)==12
# Paired rare q90 changes vs both controls; acquisition-exclusive training roots.
for n,z in runs.items():
 s=z['seed'];q=np.array(z['per_root_q']);ctrl=[runs[f'{m}-{s}'] for m in ('signed','pos')];b=np.maximum.reduce([np.array(c['per_root_q']) for c in ctrl]);z['exclusive_q90_roots']=ev['test'][(q>=.9)&(b<.9)].tolist();z['lost_q90_vs_control_union']=ev['test'][(q<.9)&(b>=.9)].tolist()
 z['exclusive_training_hit_roots']=sorted(set(z['roots_first_hit'])-set().union(*(set(c['roots_first_hit']) for c in ctrl)))
adv=[]
for m in ('firstonly','dual','negmemless','bothmemless'):
 if all(runs[f'{m}-{s}']['eligible'] and runs[f'{m}-{s}']['rare_q']>=max(runs[f'{c}-{s}']['rare_q'] for c in ('signed','pos'))+.05 for s in (812603,947221)):adv.append(m)
out=dict(verdict='ADVANCE' if adv else 'NO_ADVANCE',eligible_winners=adv,runs=runs)
(p/'summary.json').write_text(json.dumps(out,indent=2)+'\n')
for n,z in runs.items():print(n,'rare',z['rare_q'],'broad',z['broad_q'],'roots',z['hard_hit_roots'],'unique',z['hard_unique_paths'],'hard hits',z['hard_hit_proposals'],'net/path',z['net_delta'],z['delta_path'],'exclusive',z['exclusive_q90_roots'])
print(out['verdict'],adv)
