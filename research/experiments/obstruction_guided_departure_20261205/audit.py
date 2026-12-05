from pathlib import Path
import itertools as it, json, numpy as np
P=Path(__file__).parent
def word(w):return frozenset(i for i in range(w.bit_length()) if w>>i&1)
def verify_pack(c,n):
 ws=[word(w) for w in c];assert len(set(ws))==len(ws) and all(len(w)==3 and max(w)<n for w in ws)
 pairs=[tuple(p) for w in ws for p in it.combinations(sorted(w),2)];assert len(set(pairs))==len(pairs)
def check_root(c,n):
 verify_pack(c,n);owners={}
 for j,w in enumerate(c):
  for p in it.combinations(sorted(word(w)),2):owners[p]=j
 group=[[] for w in c]
 for t in it.combinations(range(n),3):
  b={owners[p] for p in it.combinations(t,2) if p in owners}
  assert b
  if len(b)==1:group[next(iter(b))].append(set(t))
 for g in group:assert all(len(a&b)>1 for a,b in it.combinations(g,2))
def audit_panel(recs,n,known=None):
 if known is not None:verify_pack(known,n);assert len(known)==n*(n-1)//6
 count=0
 for r in recs:
  check_root(r['root'],n)
  for m,x in r['arms'].items():
   y=x['witness']
   if y is None:continue
   verify_pack(y,n);assert len(y)==len(r['root'])+1
   z=x['attempts'][-1];mask=z['release'] if isinstance(z,dict) else z[0]
   assert mask.bit_count()==3 and set(w for i,w in enumerate(r['root']) if not mask>>i&1)<=set(y);count+=1
 return dict(roots=len(recs),verified_witnesses=count)
def check_sort(net,n):
 x=((np.arange(1<<n,dtype=np.uint32)[:,None]>>np.arange(n,dtype=np.uint32))&1).astype(np.uint8)
 for a,b in net:
  p=x[:,a].copy();q=x[:,b].copy();x[:,a]=np.minimum(p,q);x[:,b]=np.maximum(p,q)
 return bool(np.all(x[:,1:]>=x[:,:-1]))
def main():
 report={}
 for f in sorted(P.glob('results-*.json'))+sorted(P.glob('online-*.json')):
  d=json.loads(f.read_text());report[f.name]=audit_panel(d['records'],d['n'],d['known'])
 d=json.loads((P/'learned.json').read_text())
 for n,rs in d['test'].items():report['learned-'+n]=audit_panel(rs,int(n))
 for f in sorted(P.glob('sort-*.json')):
  d=json.loads(f.read_text());n=d['n'];assert check_sort(d['ref']['net'],n);c=0
  for r in d['records']:
   assert check_sort(r['root'],n)
   assert all(not check_sort(r['root'][:j]+r['root'][j+1:],n) for j in range(len(r['root'])))
   for v in r['arms'].values():
    if v['witness'] is not None:assert check_sort(v['witness'],n) and len(v['witness'])==len(r['root'])-1;c+=1
  report[f.name]=dict(roots=len(d['records']),verified_witnesses=c)
 print(report);(P/'audit.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':main()
