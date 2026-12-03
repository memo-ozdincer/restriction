"""Independent local truth-table and final-word audit of all saved rewrite traces."""
from pathlib import Path
import json,itertools,collections,gzip,time
P=Path(__file__).resolve().parent;SRC=P.parent.parent/'alchemy_compression'
def scalar_perm(w,acts,n):
 vals=list(range(1<<n))
 for g in w:
  i,j=acts[g];vals=[v^(((v>>i)&1)<<j) for v in vals]
 return tuple(vals)
def opts(name):
 if name.startswith('wider'):n=int(name[5]);line='line' in name
 else:n=4;line=False
 return n,[p for p in itertools.permutations(range(n),2) if not line or abs(p[0]-p[1])==1]
def read(f):return (gzip.open(f,'rt') if f.suffix=='.gz' else f.open())
def main():
 t=time.time();archive=json.loads((SRC/'seed42.dataset.json').read_text())['test'];out={}
 for f in sorted(list(P.glob('*_raw.jsonl'))+list(P.glob('*_raw.jsonl.gz'))):
  n,act=opts(f.name);cache={};stats=collections.defaultdict(list);counts=0;total_edits=0
  with read(f) as ff:
   for line in ff:
    r=json.loads(line);root=tuple(r.get('root',archive[r['id']]));w=root
    for i,k,z in r['edits']:
     z=tuple(z);old=w[i:i+k];assert 0<=i<=len(w) and 0<=k<=3 and len(z)<=3
     for x in (old,z):
      if x not in cache:cache[x]=scalar_perm(x,act,n)
     assert cache[old]==cache[z];w=w[:i]+z+w[i+k:];assert len(w)<=40;total_edits+=1
    assert len(r['edits'])==24 and w==tuple(r['end']);assert scalar_perm(root,act,n)==scalar_perm(w,act,n);counts+=1;stats[r['arm']].append(len(w))
  out[f.name]=dict(rows=counts,verified_edits=total_edits,means={k:sum(v)/len(v) for k,v in stats.items()});print(f.name,counts,out[f.name]['means'],flush=True)
 (P/'audit_raw.json').write_text(json.dumps(dict(wall=time.time()-t,files=out),indent=2))
if __name__=='__main__':main()
