import gzip,json,hashlib,heapq
from collections import Counter
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
S=P.parent/'consequence_council_20261203/compiled_reward'
data=np.load(S/'data.npz')['test']; modes=['frozen','raw','compiled']
def verify(m,seq):
 rows=[sum(int(b)<<j for j,b in enumerate(r)) for r in m]
 for a in seq:
  c,t=divmod(int(a),8);assert c!=t and 0<=c<8
  rows[t]^=rows[c]
 return rows==[1<<i for i in range(8)]
def canonical(seq):
 # Adjacent gate commutes exactly when neither target equals the other's control.
 n=len(seq);edges=[[] for _ in seq];ind=[0]*n
 for i,a in enumerate(seq):
  c,t=divmod(a,8)
  for j in range(i+1,n):
   d,u=divmod(seq[j],8)
   if t==d or u==c:edges[i].append(j);ind[j]+=1
 heap=[(a,i) for i,a in enumerate(seq) if ind[i]==0];heapq.heapify(heap);out=[]
 while heap:
  a,i=heapq.heappop(heap);out.append(a)
  for j in edges[i]:
   ind[j]-=1
   if not ind[j]:heapq.heappush(heap,(seq[j],j))
 assert len(out)==n
 return tuple(out)
def stats(seq):
 n=len(seq);counts=Counter(seq)
 return dict(n=n,distinct=len(counts),collision=sum(v*(v-1) for v in counts.values())/(n*(n-1)) if n>1 else None)
out={};hashes={'data.npz':hashlib.sha256((S/'data.npz').read_bytes()).hexdigest()}
for mode in modes:
 f=S/mode/'report.json.gz';r=json.load(gzip.open(f,'rt'));hashes[str(f.relative_to(S))]=hashlib.sha256(f.read_bytes()).hexdigest()
 cs=r['eval']['50']['candidates'];rows=[]
 for i,group in enumerate(cs):
  assert len(group)==50;valid=[];scores=[];rawcanon=[];compcanon=[]
  for z in group:
   raw=z['raw'];ok=verify(data[i],raw);assert ok==(z['status']=='valid')
   if not ok:scores.append((100,100));continue
   comp=z['compiled'];assert verify(data[i],comp);rc=canonical(raw);cc=canonical(comp);assert verify(data[i],rc) and verify(data[i],cc)
   valid.append((tuple(raw),tuple(comp)));rawcanon.append(rc);compcanon.append(cc);scores.append((len(raw),len(comp)))
  sc=np.array(scores);assert len(sc)==50
  rows.append(dict(root=i,valid=len(valid),raw=stats([a for a,b in valid]),compiled=stats([b for a,b in valid]),raw_canonical=stats(rawcanon),compiled_canonical=stats(compcanon),compiled_mean=float(sc[:,1].mean()),min_by_k={str(k):int(sc[:k,1].min()) for k in [1,4,8,16,50]},strict_inversion=bool(sc[sc[:,0]==sc[:,0].min(),1].min()>sc[:,1].min()),scores=scores))
 out[mode]=rows
summary={}
for mode,rows in out.items():
 summary[mode]={k:{m:float(np.mean([r[k][m] for r in rows if r[k][m] is not None])) for m in ['distinct','collision']} for k in ['raw','compiled','raw_canonical','compiled_canonical']}
 summary[mode].update(valid=int(sum(r['valid'] for r in rows)),compiled_mean=float(np.mean([r['compiled_mean'] for r in rows])),min_by_k={str(k):float(np.mean([r['min_by_k'][str(k)] for r in rows])) for k in [1,4,8,16,50]},strict_inversions=sum(r['strict_inversion'] for r in rows),median_compiled_classes=float(np.median([r['compiled_canonical']['distinct'] for r in rows])))
print(json.dumps(summary,indent=2))
(P/'results.json').write_text(json.dumps(dict(source_hashes=hashes,summary=summary,rows=out),indent=2)+'\n')
