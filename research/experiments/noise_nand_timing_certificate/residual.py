"""Reconstruct exact final-tick erroneous node IDs; never change original scores."""
from pathlib import Path
import concurrent.futures,json,os
import numpy as np
from timing import bank

def collect(f):
 z=json.loads(f.read_text());p=Path('policies')/z['policy'];r=json.loads(p.read_text());w={k:np.array(v,'f') for k,v in r['weights'].items()};ch,o,x,V,dep,m=bank(z['bank'])
 assert m==z['meta']
 N=len(ch);H=len(w['bias']);M=w['left'] if 'left'in w else w['near'];ix=np.flatnonzero(ch[:,0]>=0);a,b=ch[ix].T;end=z['extended'];rows=[]
 for rr in z['rows']:
  snap=rr['snapshots'][str(end)];s=rr['start'];n=rr['n']
  if not any(snap['gate_errors']) and not any(snap['output_errors']):rows.extend(dict(operand_index=s+i,wrong_gate_ids=[],wrong_output_positions=[]) for i in range(n));continue
  xx=x[s:s+n];y=V[s:s+n];h=np.zeros((n,N,H),'f');bx=xx@w['obs']+w['bias']
  for t in range(end):
   near=np.zeros_like(h);near[:,ix]=h[:,a]+h[:,b];h=np.tanh(h@w['self']+near@M+bx)
  logits=h@w['out']+w['ob']
  if logits.ndim==2:p=np.exp(-np.logaddexp(0.,-logits))>.5
  else:
   zz=logits-logits.max(axis=-1,keepdims=True);pp=np.exp(zz);pp/=pp.sum(axis=-1,keepdims=True);p=pp.argmax(-1)
  err=p!=y
  assert np.array_equal(err[:,ix].sum(1),snap['gate_errors'])
  assert np.array_equal(err[:,o].sum(1),snap['output_errors'])
  assert [int(err[:,dep==i].sum()) for i in range(1,int(dep.max())+1)]==snap['gate_errors_by_depth']
  for i in range(n):
   rows.append(dict(operand_index=s+i,wrong_gate_ids=ix[err[i,ix]].tolist(),wrong_output_positions=np.flatnonzero(err[i,o]).tolist()))
 out=dict(bank=z['bank'],policy=z['policy'],end=end,rows=rows,count_match=True);Path('residuals',f.name).write_text(json.dumps(out,separators=(',',':'))+'\n')
if __name__=='__main__':
 Path('residuals').mkdir(exist_ok=True)
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as e:
  # This worker is CPU-bound; launch independent Python processes below.
  pass
 import sys,subprocess
 if len(sys.argv)>1:collect(Path(sys.argv[1]))
 else:
  def job(f):subprocess.run([sys.executable,__file__,str(f)],check=True)
  with concurrent.futures.ThreadPoolExecutor(max_workers=64) as e:list(e.map(job,sorted(Path('results').glob('*.json'))))
