from run import *
import importlib.util,gzip
s=EX/'noise_addition_selected/base.py'
spec=importlib.util.spec_from_file_location('actual_native',s);native=importlib.util.module_from_spec(spec);spec.loader.exec_module(native)
if __name__=='__main__':
 for packed in sorted(P.glob('K*.json.gz')):
  f=packed.with_suffix('');r=json.loads(gzip.open(packed,'rt').read());w={k:np.array(v,'f') for k,v in json.loads((EX/r['source']).read_text())['weights'].items()}
  c=json.loads((P.parent/'adder_context'/f.name).read_text());L=np.array(c['proposal']['L0']);tar=np.array(c['proposal']['B000']);center=L.mean(0)
  x=np.zeros((1,2,4),'f');x[0,0,2]=1
  _,_,(hist,_,h)=native.forward(w,x,512,cache=True)
  H=np.stack([z[0] for z in hist]+[h])[:,0]
  old=np.load(P/f'{f.stem}.npz')
  src=H[:,0];par=H[:,1];diff=max(float(np.max(np.abs(src-old['native_source']))),float(np.max(np.abs(par-old['native_parent']))))
  ww={k:v.astype('d') for k,v in w.items()};seed=np.random.default_rng(71103);initial=par[:129].astype('d');arms={}
  for mode in ('midpoint','uniform','corners'):
    a=initial.copy()
    for _ in range(512):
      c1=center if mode=='midpoint' else seed.uniform(L[0],L[1],a.shape) if mode=='uniform' else np.where(seed.integers(2,size=a.shape),L[1],L[0])
      a=np.tanh(a@ww['self']+c1@ww['near']+ww['bias'])
    arms[mode]=dict(n=len(a),correct=int((~metric(ww,a).any(1)).sum()),inside=int(incl(a,tar).sum()))
  out=dict(candidate=f.name,source_sha=r['source_sha'],actual_native_source_hash=hashfile(s),max_original_vs_direct_loop_difference=diff,source_first_entry=next((i for i,a in enumerate(src) if incl(a,L)),None),parent_first_entry=next((i for i,a in enumerate(par) if incl(a,tar)),None),arms=arms)
  np.savez_compressed(P/f'native-replay-{f.stem}.npz',source=src,parent=par)
  (P/f'native-replay-{f.stem}.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
