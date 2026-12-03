"""Classical Gaussian elimination, exact scalar verification; not PMH implementation."""
import json,itertools,random,collections,gzip
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent

def gates(n):return list(itertools.permutations(range(n),2))
def mat(w,n):
 r=list(1<<i for i in range(n));a=gates(n)
 for g in w:i,j=a[g];r[j]^=r[i]
 return r

def synth(rows,order,n):
 r=rows.copy();a=gates(n);ix={g:k for k,g in enumerate(a)};seq=[]
 def add(i,j):r[j]^=r[i];seq.append(ix[i,j])
 for k, col in enumerate(order):
  rem=order[k:];p=min((i for i in rem if r[i]>>col&1),key=lambda i:(i!=col,r[i].bit_count()))
  if p!=col:add(p,col);add(col,p);add(p,col)
  assert r[col]>>col&1
  for j in range(n):
   if j!=col and (r[j]>>col)&1:add(col,j)
 assert r==[1<<i for i in range(n)];seq=seq[::-1];assert mat(seq,n)==rows;return seq

def scalar(w,n):
 a=gates(n);out=[]
 for x in range(1<<n):
  for g in w:i,j=a[g];x^=((x>>i)&1)<<j
  out.append(x)
 return out

def main():
 out={}
 for n in (5,6,8):
  f=P/f'wider{n}_raw.jsonl'; lines=f.read_text().splitlines() if f.exists() else gzip.open(str(f)+'.gz','rt').read().splitlines();raw=[json.loads(x) for x in lines];roots={r['id']:r['root'] for r in raw};rng=random.Random(812333+n);result=[]
  for j,w in sorted(roots.items()):
   target=mat(w,n);base=synth(target,list(range(n)),n);best=min([w,base]+[synth(target,rng.sample(range(n),n),n) for _ in range(127)],key=len);assert scalar(w,n)==scalar(best,n)==scalar(base,n);result.append(dict(id=j,gaussian=len(base),best128=min(len(best),len(w)),witness=best))
  stats={k:float(np.mean([r[k] for r in result])) for k in ['gaussian','best128']};out[n]=dict(stats=stats,rows=result);print(n,stats)
 (P/'classical.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':main()
