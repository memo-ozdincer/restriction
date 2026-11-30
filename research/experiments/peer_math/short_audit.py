import argparse,json,hashlib
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix
import env
def main():
 a=argparse.ArgumentParser();a.add_argument('--results',type=Path,required=True);args=a.parse_args();P=args.results;out=[];overlap=[]
 for k in ('linear4','perm3'):
  st,T,D,F=env.graph(k);ids={s:i for i,s in enumerate(st)};z=np.load(P/f'{k}-graph-audit.npz');alltest=z['alltest'];orbit=z['orbit']
  m=json.loads((P/f'{k}-metadata.json').read_text());assert m['transition_sha256']==hashlib.sha256(T.tobytes()).hexdigest()
  test=[q for q in m['tasks'] if q['split']=='test'];testids={q['root'] for q in test};orbs={q['orbit'] for q in test}
  source=json.loads((P/f'{k}-source.json').read_text())
  for s in source:
   seen=set()
   for r in s['rows']:
    state=r['root'];seen.add(state)
    for a in r['prefix']+r['suffix']:state=int(T[state,a]);seen.add(state)
   overlap.append(dict(kind=k,seed=s['seed'],source_states=len(seen),heldout_roots=len(seen&testids),heldout_orbits=len({int(orbit[i]) for i in seen}&orbs),heldout_root_count=len(testids)))
  for seed in range(42,46):
   for mode in ('ordinary','own','peer','own-switch','peer-switch'):
    with np.load(P/f'{k}-seed{seed}-{mode}.npz') as w:
     h=np.tanh(F.astype(np.float64)@w['w0'].astype(np.float64)+w['w1']);p=h@w['w2'].astype(np.float64)+w['w3'];p-=p.max(1,keepdims=True);p=np.exp(p);p/=p.sum(1,keepdims=True)
    M=csr_matrix((p.ravel(),(np.repeat(np.arange(len(st)),12),T.ravel())),shape=(len(st),len(st)));v=(D==0).astype(float);V=[v.copy()]
    for i in range(m['horizon']):v=M@v;v[0]=1;V.append(v.copy())
    V=np.array(V);assert np.max(np.abs(V[-1]-np.load(P/f'{k}-seed{seed}-{mode}-exact.npz')['v']))<2e-5
    hit=(1-V[:-1]).sum(0)
    def summarize(ix):
     return dict(n=len(ix),optimal=float(V[D[ix],ix].mean()),plus2=float(V[D[ix]+2,ix].mean()),plus4=float(V[D[ix]+4,ix].mean()),plus8=float(V[D[ix]+8,ix].mean()),mean_truncated_hitting_time=float(hit[ix].mean()))
    row=dict(kind=k,seed=seed,mode=mode,hard=summarize(np.array([q['root'] for q in test if q['label']=='hard'])),moderate=summarize(np.array([q['root'] for q in test if q['label']=='moderate'])),full_depth=[dict(distance=d,**summarize(np.flatnonzero((D==d)&alltest))) for d in range(1,int(D.max())+1)])
    out.append(row)
 (P/'short_audit.json').write_text(json.dumps(dict(results=out,source_success_trace_overlap=overlap),indent=2))
 for k in ('linear4','perm3'):
  print(k)
  for mode in ('ordinary','own','peer','own-switch','peer-switch'):
   r=[q['hard'] for q in out if q['kind']==k and q['mode']==mode]
   print(mode,[(x,round(np.mean([q[x] for q in r]),5)) for x in ('optimal','plus2','plus4','plus8','mean_truncated_hitting_time')])
 print(overlap)
if __name__=='__main__':main()
