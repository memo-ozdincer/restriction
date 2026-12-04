import json,gzip,hashlib
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
I=[1<<i for i in range(8)]
def verify(x,seq):
 rows=[sum(int(b)<<j for j,b in enumerate(row)) for row in x]
 for a in seq:
  c,t=divmod(int(a),8);assert 0<=c<8 and 0<=t<8 and c!=t;rows[t]^=rows[c]
 return rows==I
def sha(w):return hashlib.sha256(b''.join(w[k].tobytes() for k in sorted(w.files))).hexdigest()
d=np.load(P/'data.npz');rows=[];digests=set()
for folder in sorted(P.glob('results/*')):
 if not folder.is_dir():continue
 p=folder/'report.json.gz';r=json.load(gzip.open(p,'rt'));mode=r['mode']
 assert r['initial']==sha(np.load(P/'weights.npz'))
 if (folder/'final.npz').exists():assert r['final']==sha(np.load(folder/'final.npz'))
 trvalid=0;trcount=0;nonzero=0;active=0
 if mode!='frozen':
  train=json.load(gzip.open(folder/'train_raw.json.gz','rt'));hist=json.load(open(folder/'history.json'));assert len(train)==len(hist)==64
  for t,row in enumerate(train):
   rr=[];cc=[]
   for i,z in enumerate(row['seqs']):
    m=d['train'][t,i//8];s=z['raw'];ok=verify(m,s);rr.append(-len(s) if ok else -101)
    if ok:assert z['compiled'] is not None and verify(m,z['compiled']) and len(z['compiled'])<=len(s);cc.append(-len(z['compiled']));trvalid+=1
    else:assert z['compiled'] is None;cc.append(-101)
    trcount+=1
   assert rr==row['raw'] and cc==row['compiled'];cc=np.asarray(cc).reshape(16,8)
   if mode=='mean_loo':a=cc-(cc.sum(1,keepdims=True)-cc)/7
   elif mode=='max_loo':a=cc.max(1,keepdims=True)-np.stack([np.max(np.delete(cc,i,axis=1),axis=1) for i in range(8)],axis=1)
   else:a=(cc-cc.mean(1,keepdims=True))/(cc.std(1,keepdims=True)+1e-8)
   assert np.allclose(a.ravel(),row['advantages'],atol=1e-6);nonzero+=int((a!=0).sum())
   active+=hist[t]['backward']
  digests.add(r['uniform_sha']);assert trcount==8192 and trvalid==r['train_compiler']['calls']
 evtotal=0;evvalid=0;res={}
 for k,z in r['eval'].items():
  a=[];b=[]
  for i,g in enumerate(z['candidates']):
   assert len(g)==int(k);ra=[];ca=[]
   for x in g:
    ok=verify(d['test'][i],x['raw']);assert ok==(x['status']=='valid')
    if ok:assert verify(d['test'][i],x['compiled']);ra.append(len(x['raw']));ca.append(len(x['compiled']));evvalid+=1
    else:ra.append(100);ca.append(100)
    evtotal+=1
   a.append(ra);b.append(ca)
  a=np.asarray(a);b=np.asarray(b);assert a.min(1).tolist()==z['raw_best'] and b.min(1).tolist()==z['compiled_best'];assert b[np.arange(len(b)),a.argmin(1)].tolist()==z['raw_winner_compiled']
  res[k]=dict(mean=float(b.min(1).mean()),solved=int((b.min(1)<100).sum()),calls=z['calls'],wall=z['wall'],per_root=b.min(1).tolist())
 assert evtotal==200*(1+4+8+50);assert evvalid+trvalid==r['total_compiler']['calls']
 rows.append(dict(arm=folder.name,mode=mode,lr_scale=r['lr_scale'],train_proposals=trcount,train_valid=trvalid,nonzero_adv=nonzero,backward_decisions=active,train_compiler=r['train_compiler'],trainwall=r['trainwall'],startup=r['startup'],eval=res))
assert len(rows)==8 and len(digests)==1
base=next(x for x in rows if x['mode']=='frozen');bestmean=min([x for x in rows if x['mode'] in ('mean_loo','compiled')],key=lambda x:x['eval']['8']['mean'])
for x in rows:
 z=x['eval']['8'];u=np.asarray(z['per_root']);v=np.asarray(base['eval']['8']['per_root'])
 x['vs_frozen']=[int((u<v).sum()),int((u==v).sum()),int((u>v).sum())]
 x['quality_gate']=bool(base['eval']['8']['mean']-z['mean']>=.3-1e-9 and bestmean['eval']['8']['mean']-z['mean']>=.2-1e-9 and x['vs_frozen'][0]>x['vs_frozen'][2] and z['solved']>=base['eval']['8']['solved']-2)
 print(x['arm'], z['mean'],z['solved'],x['vs_frozen'],x['quality_gate'],z['wall'],'adv',x['nonzero_adv'])
(P/'summary.json').write_text(json.dumps(dict(rows=rows,source_weights_sha=sha(np.load(P/'weights.npz')),uniform_sha=next(iter(digests)),best_mean_rival=bestmean['arm'],passed_quality=[x['arm'] for x in rows if x['mode']=='max_loo' and x['quality_gate']]),indent=2)+'\n')
