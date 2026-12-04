from pathlib import Path
import numpy as np,json,gzip,hashlib
P=Path(__file__).resolve().parent
def read(p):return json.load(gzip.open(p,'rt'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
d=np.load(P/'matrices.npz');assert len({m.tobytes() for m in np.concatenate([d['cal'],d['test'].reshape(-1,8,8)])})==256
lock=json.load(open(P/'LOCK.json'));summary=json.load(open(P/'summary.json'));assert summary['lock_sha']==sha(P/'LOCK.json') and lock['matrix_sha']==sha(P/'matrices.npz')
I=np.eye(8,dtype=np.uint8)
def replay(path):
 # Reduction path inverted independently on all basis vectors to reconstruct matrix from I.
 a=I.copy()
 for t in reversed(path):
  c,r=divmod(t,8);assert c!=r and c<8;a[r]^=a[c]
 return a
def key(r):return f"{r['method']}-{r['n']}-{r['m']}"
allcounts=dict(cal=0,test=0,raw_verified=0,raw_failed=0,compiled=0)
banks={}
for bank,records in [('cal',read(P/'calibration.json.gz')),('test',read(P/'test.json.gz'))]:
 for r in records:
  roots=d['cal'] if bank=='cal' else d['test'][r['panel']]
  cnt=failed=0;actual=[]
  for x,rows in zip(roots,r['rows']):
   assert len(rows)==r['n'];assert [z['frame'] for z in rows]==list(range(r['n']))
   good=[]
   for z in rows:
    ok=np.array_equal(x,replay(z['path']));assert ok==(z['status']=='solved')
    if ok:
     allcounts['raw_verified']+=1;assert z['length']==len(z['path']);good.append(z)
    else:
     failed+=1;allcounts['raw_failed']+=1;assert 'compiled' not in z
   best=sorted(good,key=lambda z:(z['length'],z['frame']))[:r['m']]
   assert {z['frame'] for z in best}=={z['frame'] for z in rows if 'compiled' in z}
   for z in best:
    assert np.array_equal(x,replay(z['compiled'])) and len(z['compiled'])<=len(z['path']);cnt+=1;allcounts['compiled']+=1
   actual.append(min((len(z['compiled']) for z in best),default=100))
  assert r['failed']==failed and r['compile_calls']==cnt and r['winners']==actual and r['quality']==float(np.mean(actual))
  allcounts[bank]+=1
  if bank=='test':banks[key(r),r['panel']]=r
res=[]
for q in lock['choices']:
 item=dict(scale=q['scale'],budget=q['budget'],choices={})
 for arm in ['joint','restricted','pyzx','pyzx_fixed','neural_fixed']:
  name=q.get(arm,{'pyzx_fixed':'pyzx-50-8','neural_fixed':'neural-8-8'}.get(arm))
  if not name:continue
  rs=[banks[name,j] for j in range(3)];v=np.array([r['winners'] for r in rs]).ravel()
  z=dict(schedule=name,mean=float(v.mean()),panel_means=[r['quality'] for r in rs],times=[r['seconds'] for r in rs],feasible_all=all(r['seconds']<=q['budget'] for r in rs),failed=int((v==100).sum()))
  item['choices'][arm]=z
 j=item['choices'].get('joint');r=item['choices'].get('restricted')
 if j and r:
  x=np.array([banks[j['schedule'],i]['winners'] for i in range(3)]).ravel();y=np.array([banks[r['schedule'],i]['winners'] for i in range(3)]).ravel()
  item.update(joint_vs_restricted=[int((x<y).sum()),int((x==y).sum()),int((x>y).sum())],gain=r['mean']-j['mean'],advance=bool(j['feasible_all'] and r['feasible_all'] and r['mean']-j['mean']>=.2 and j['failed']==0))
 res.append(item)
out=dict(counts=allcounts,budgets=res)
(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
