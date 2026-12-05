"""One-shot verification and summary of recovered remote artifacts."""
import json,pathlib,statistics
P=pathlib.Path(__file__).resolve().parent
def read(f):return [json.loads(x) for x in (P/f).read_text().splitlines()]
def verify(r,seq):
 x=r['matrix'];n=r['n']
 for g in seq:
  a,b=divmod(g,n);assert a!=b and 0<=a<n and 0<=b<n;x^=((x>>(n*a))&((1<<n)-1))<<(n*b)
 assert x==sum(1<<(i*(n+1))for i in range(n))
roots={r['id']:r for r in json.loads((P/'roots.json').read_text())}
assert len(roots)==96
baselines=read('pyzx.jsonl');assert len(baselines)==96
by_py={r['root']:r for r in baselines};assert set(by_py)==set(roots)
for id,r in by_py.items():
 verify(roots[id],r['best']);verify(roots[id],r['direct'])
rows=[];setups=[];fits=[];selectors=[]
for n in (7,8):
 for r in read(f'beam-{n}.jsonl'):
  if r.get('setup'):setups.append(r)
  elif r.get('fit'):fits.append(r)
  elif r.get('selector'):selectors.append(r)
  else:
   assert r['n']==n
   if r['found']:verify(roots[r['root']],r['witness']);assert r['cost']==len(r['witness'])
   else:assert r['cost']==-1 and not r['witness']
   rows.append(r)
assert len(rows)==96*3*6
keys={(r['root'],r['beam'],r['mode']):r for r in rows};assert len(keys)==len(rows)
def hybrid(r):
 p=len(by_py[r['root']]['best']);return min(p,r['cost']) if r['found'] else p
summary=[]
for n in (7,8):
 for w in (1,8,32):
  for mode in range(6):
   g=[r for r in rows if r['n']==n and r['beam']==w and r['mode']==mode]
   assert len(g)==48
   baseline=[keys[r['root'],w,0] for r in g]
   for panel in ('all','public','synthetic'):
    z=[(r,b)for r,b in zip(g,baseline)if panel=='all' or ('synthetic' in r['root'])==(panel=='synthetic')]
    g1=[r for r,b in z];b1=[b for r,b in z]
    p=[len(by_py[r['root']]['best'])for r in g1];d=[len(by_py[r['root']]['direct'])for r in g1]
    h=[hybrid(r)for r in g1];hb=[hybrid(b)for b in b1]
    rec=dict(n=n,beam=w,mode=mode,panel=panel,roots=len(z),found=sum(r['found']for r in g1),
      mean_solved=statistics.mean(r['cost']for r in g1 if r['found']) if any(r['found']for r in g1) else None,
      mean_pyzx48=statistics.mean(p),mean_pyzx_direct=statistics.mean(d),mean_hybrid=statistics.mean(h),
      improve_pyzx=sum(a<b for a,b in zip(h,p)),wins_vs_structural=sum(a<b for a,b in zip(h,hb)),losses_vs_structural=sum(a>b for a,b in zip(h,hb)),
      sum_seconds=sum(r['seconds']for r in g1),sum_pyzx48_seconds=sum(by_py[r['root']]['seconds']for r in g1),
      proposals=sum(r['proposals']for r in g1),queries=sum(r['queries']for r in g1),cap_count=sum(r['timed_or_cap']for r in g1))
    summary.append(rec)
for r in summary:
 if r['panel']=='all':print(r)
print('Verified completed beam witnesses',sum(r['found']for r in rows),'all PyZX witnesses',2*len(roots))
print('Baseline staging agreement',sum(r['same_best']for r in baselines),sum(r['same_direct']for r in baselines))
print('selectors',selectors)
(P/'summary.json').write_text(json.dumps(dict(setups=setups,fits=fits,selectors=selectors,summary=summary,verified_completed_beam=sum(r['found']for r in rows),verified_pyzx=2*len(roots),baseline_match_best=sum(r['same_best']for r in baselines),baseline_match_direct=sum(r['same_direct']for r in baselines)),indent=2)+'\n')
