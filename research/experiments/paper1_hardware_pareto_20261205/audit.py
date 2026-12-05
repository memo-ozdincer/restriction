from pathlib import Path
import numpy as np,hashlib,json,gzip,math
P=Path(__file__).parent;E=P.parent
def independently_check(x,seq,n,kind):
 # independently reconstruct forward map from reversed reduction; vector operations on all n basis inputs
 a=np.eye(n,dtype=np.uint8);height=1 if kind=='line' else max(i for i in range(1,math.isqrt(n)+1) if n%i==0);w=n//height
 levels=[0]*n
 for p in seq:
  c,t=divmod(p,n);assert 0<=c<n and 0<=t<n and abs(c//w-t//w)+abs(c%w-t%w)==1
  l=max(levels[c],levels[t])+1;levels[c]=levels[t]=l
 for p in reversed(seq):c,t=divmod(p,n);a[t,:]^=a[c,:]
 assert np.array_equal(a,x)
 return len(seq),max(levels,default=0)
def main():
 roots={r['name']:np.asarray(r['x'],dtype=np.uint8) for r in json.load(gzip.open(E/'paper1_postcompile_prune_20261203/archive.json.gz','rt'))}
 records=json.load(gzip.open(P/'results-both.json.gz','rt'))['records'];ret={'roots':len(records),'archived_witnesses':0,'kms_witnesses':0,'large_witnesses':0}
 for r in records:
  for fam,rr in r['families'].items():
   for v in rr:
    if 'native' not in v:continue
    seq=v['native'];assert independently_check(roots[r['name']],seq,r['width'],r['topology'])==tuple(v['cost'][:2]);assert hashlib.sha256(np.asarray(seq,dtype='<u4').tobytes()).hexdigest()==v['native_hash'];ret['archived_witnesses']+=1
 for r in json.load(gzip.open(P/'kms-archive.json.gz','rt')):
  assert independently_check(roots[r['name']],r['native'],r['width'],r['topology'])==tuple(r['cost'][:2]);ret['kms_witnesses']+=1
 for r in json.load(gzip.open(P/'large.json.gz','rt')):
  n=r['width'];x=np.eye(n,dtype=np.uint8)
  for p in reversed(r['known']):c,t=divmod(p,n);x[t,:]^=x[c,:]
  for v in r['candidates']+[r['kms']]:
   if 'native' not in v:continue
   assert independently_check(x,v['native'],n,r['topology'])==tuple(v['cost'][:2]);ret['large_witnesses']+=1
 print(ret);(P/'audit.json').write_text(json.dumps(ret,indent=2))
if __name__=='__main__':main()
