import json,gzip,hashlib
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
I=[1<<i for i in range(8)]
def verify(x,seq):
 # Independent GF(2) linear map row tracking; equality iff all 2^8 inputs equal.
 rows=[sum(int(b)<<j for j,b in enumerate(row)) for row in x]
 for a in seq:
  c,t=divmod(int(a),8);assert 0<=c<8 and 0<=t<8 and c!=t
  rows[t]^=rows[c]
 return rows==I
def sha(w):return hashlib.sha256(b''.join(w[k].tobytes() for k in sorted(w.files))).hexdigest()
def main():
 data=np.load(P/'data.npz');summary={};reports={}
 for mode in ('raw','compiled','frozen'):
  d=P/mode;rep=json.load(gzip.open(d/'report.json.gz','rt'));reports[mode]=rep;rawcount=solvedcount=0
  assert sha(np.load(d/'final.npz'))==rep['final'];assert sha(np.load(P/'weights.npz'))==rep['initial']
  if mode!='frozen':
   hist=json.loads((d/'history.json').read_text());train=json.load(gzip.open(d/'train_raw.json.gz','rt'))
   assert len(hist)==len(train)==64
   for t,row in enumerate(train):
    assert len(row['seqs'])==128;rr=[];cc=[]
    for i,r in enumerate(row['seqs']):
     x=data['train'][t,i//8];s=r['raw'];ok=verify(x,s);rr.append(-len(s) if ok else -101)
     if ok:
      assert r['compiled'] is not None and verify(x,r['compiled']);assert len(r['compiled'])<=len(s);cc.append(-len(r['compiled']));solvedcount+=1
     else:assert r['compiled'] is None;cc.append(-101)
     rawcount+=1
    assert rr==row['raw'] and cc==row['compiled'];rr=np.asarray(rr).reshape(16,8);cc=np.asarray(cc).reshape(16,8);z=rr if mode=='raw' else cc;adv=(z-z.mean(1,keepdims=True))/(z.std(1,keepdims=True)+1e-8)
    assert np.allclose(adv.ravel(),row['advantages'],atol=1e-6);rv=cc[np.arange(16),rr.argmax(1)];assert int((rv<cc.max(1)).sum())==hist[t]['rank_flips']
   assert solvedcount==rep['train_compiler']['calls'];assert rawcount==rep['physical_proposals']
  evcount=evsolved=0
  for K,r in rep['eval'].items():
   rr=[];cc=[];K=int(K)
   for j,cands in enumerate(r['candidates']):
    assert len(cands)==K;ra=[];ca=[]
    for z in cands:
     ok=verify(data['test'][j],z['raw']);assert ok==(z['status']=='valid');ra.append(len(z['raw']) if ok else 100)
     if ok:assert verify(data['test'][j],z['compiled']);ca.append(len(z['compiled']));evsolved+=1
     else:ca.append(100)
     evcount+=1
    rr.append(ra);cc.append(ca)
   rr=np.asarray(rr);cc=np.asarray(cc);assert rr.min(1).tolist()==r['raw_best'];assert cc.min(1).tolist()==r['compiled_best'];rv=cc[np.arange(100),rr.argmin(1)];assert rv.tolist()==r['raw_winner_compiled'] and int((rv>cc.min(1)).sum())==r['rank_reversals']
  assert rep['total_compiler']['calls']==solvedcount+evsolved
  summary[mode]=dict(training_proposals=rawcount,training_valid=solvedcount,eval_proposals=evcount,eval_valid=evsolved,all_raw_and_compiled_semantics_verified=True)
 assert reports['raw']['uniform_sha']==reports['compiled']['uniform_sha'];assert len({v['initial'] for v in reports.values()})==1
 (P/'verified.json').write_text(json.dumps(summary,indent=2)+'\n');print(summary)
if __name__=='__main__':main()
