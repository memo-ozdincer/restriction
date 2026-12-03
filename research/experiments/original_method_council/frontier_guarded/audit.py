"""Independent local NumPy adjudication of all saved terminal truth and paired trace counts."""
import gzip,json
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
for mode in ('rl','ce'):
 d=json.loads((P/f'{mode}_results.json').read_text());rows=json.load(gzip.open(P/f'{mode}_raw.json.gz','rt'));checks=[]
 for r,s in zip(rows,d['panels']):
  C=r['contexts'];V=len(r['bitstrings']);y=np.empty((C,2,2,V),int)
  # Independently evaluate from prefix complement recursion of ordered chain,
  # using Python booleans (not imported training generator).
  def value(b):
   if len(b)==1:return bool(b[0])
   return not (value(b[:-1]) and bool(b[-1]))
  for i,v in enumerate(r['bitstrings']):
   y[:,0,0,i]=0;y[:,1,0,i]=1;y[:,:,1,i]=value(v)
  assert np.array_equal(y,r['truth']);log=np.array(r['logits']);p=np.array(r['pred']);assert np.array_equal(p,log.argmax(-1));ok=p==y[...,None]
  dur=np.logical_and.accumulate(ok[...,::-1],axis=-1)[...,::-1];a=dur[:,:,0].all(axis=2);b=dur[:,:,1].all(axis=(1,2));c=a.all(1);qual=c[:,-1]&b[:,-1];pair=dur[:,:,0]&dur[:,:,1];opp=y[:,:,0]!=y[:,:,1]
  assert np.array_equal(ok.mean(axis=(0,1,3)),s['score_by_tick']);assert np.array_equal(dur.mean(axis=(0,1,3)),s['durable_by_tick']);assert np.array_equal(a.sum((0,1)),s['shallow_all_variants_per_shallow_tick']);assert np.array_equal(c.sum(0),s['shallow_both_values_tick']);assert np.array_equal(b.sum(0),s['deep_all_values_variants_tick']);assert np.array_equal((pair&opp[...,None]).sum((0,1,2)),s['opposite_durable_both_tick']);assert int(opp.sum())==s['opposite_pairs'] and int(qual.sum())==s['both_qualified'];assert np.array_equal(c[qual].sum(0),s['qualified_shallow_tick']);assert np.array_equal(b[qual].sum(0),s['qualified_deep_tick']);checks.append(dict(bits=r['bits'],h=r['h'],terminal_truth_items=int(y.size),predicted_logits=int(p.size)))
 for a,b in ((0,1),(2,3)):
  assert np.array_equal(rows[a]['pred'],np.array(rows[b]['pred'])[...,:4])
 if mode=='rl':assert all(np.all(np.array(r['pred'])==1) for r in rows)
 print(mode,checks,'all raw metrics and first4/first8 predictions exact')
