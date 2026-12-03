"""Independent scalar replay of all completed candidates and their native prefixes."""
import json,gzip,hashlib,itertools,collections,statistics
from pathlib import Path
P=Path(__file__).resolve().parent
A=list(itertools.permutations(range(8),2));AI={a:i for i,a in enumerate(A)}
def rootpack(m):return sum(int(m[i][j])<<(8*i+j) for i in range(8) for j in range(8))
I=rootpack([[int(i==j) for j in range(8)] for i in range(8)])
def native(s,seq):
 rows=[(s>>(8*i))&255 for i in range(8)]
 for a in seq:
  i,j=A[a];rows[j]^=rows[i]
 return sum(x<<(8*i) for i,x in enumerate(rows))
def verify(m,seq):
 # independent direct all 256 assignments, not matrix row-update.
 vals=[sum((sum(m[i][j]*(a>>j&1) for j in range(8))%2)<<i for i in range(8)) for a in range(256)]
 for a in seq:i,j=A[a];vals=[v^((v>>i&1)<<j) for v in vals]
 assert vals==list(range(256))
def back(seq,k,p):
 q=[p.index(i) for i in range(8)];b=[(q[A[x][0]],q[A[x][1]]) for x in seq]
 if k in (1,2):b.reverse()
 if k in (2,3):b=[(j,i) for i,j in b]
 return [AI[z] for z in b]
def check_one(x):
 s=rootpack(x['root']);inc=x['incumbent'];verify(x['root'],inc)
 cl=x['closure'];po=x['portfolio'];as_=x['astar'];bs={}
 for k in (cl,po,as_):verify(x['root'],k['best'])
 raw=cl['raw'];buf=[];counts=collections.Counter();best=len(inc);total=0;improvements=[];solved_lengths=[]
 for rr in raw:
  if 'wave' not in rr:buf.append(rr);continue
  p=rr['expanded'];verify(x['root'],p);counts['expanded']+=1
  for r in buf:
   j=r['prefix'];a=r['gate'];prefix=p[:j]+[a];assert native(s,prefix)==r['start'];tail=r['tail'];total+=len(tail);counts[r['status']]+=1
   if r['status']=='solved':
    z=prefix+tail;assert native(s,z)==I;verify(x['root'],z);assert r['total']==len(z);solved_lengths.append(len(z))
    if len(z)<best:
     improvements.append(dict(wave=rr['wave'],prefix=j,parent_len=len(p),old_best=best,new_best=len(z),new_gate=a,sequence=z,expanded=p));best=len(z)
  assert rr['calls']==total and rr['best']==best
  buf=[]
 assert not buf and total==cl['calls'] and best==len(cl['best'])
 matched=len(inc);full=len(inc);pcalls=0;psolved=0
 for i in range(0,len(po['raw']),128):
  wave=po['raw'][i:i+128];lens=[len(z['tail']) for z in wave]
  for j,r in enumerate(wave):
   if r['status']!='solved':continue
   z=back(r['tail'],r['k'],r['p']);verify(x['root'],z);full=min(full,len(z));psolved+=1;assert len(z)==r['total']
   L=lens[j]
   completion=pcalls+(sum(min(L-1,l) for l in lens)+sum(l>=L for l in lens[:j+1]) if L else 0)
   if completion<=cl['calls']:matched=min(matched,len(z))
  pcalls+=sum(lens)
 assert pcalls==po['calls'] and full==len(po['best'])
 for v in as_['arms']:
  if v['candidate'] is not None:verify(x['root'],v['candidate'])
 return dict(id=x['id'],incumbent=len(inc),closure=len(cl['best']),portfolio=len(po['best']),astar=len(as_['best']),closure_calls=total,closure_unique=cl['unique'],portfolio_calls=pcalls,matched_portfolio=matched,closure_waves=cl['waves'],closure_proposals=cl['proposals'],counts=counts,solved_lengths=solved_lengths,portfolio_solved=psolved,improvements=improvements,astar_generated=sum(a['generated'] for a in as_['arms']),astar_expanded=sum(a['expanded'] for a in as_['arms']),astar_inserted=sum(a['inserted'] for a in as_['arms']))
if __name__=='__main__':
 expected={Path(l.split()[1]).name:l.split()[0] for l in (P/'RAW_SHA256SUMS').read_text().splitlines()}
 rows=[]
 for f in sorted((P/'remote_runs').glob('*.json.gz')):
  assert hashlib.sha256(f.read_bytes()).hexdigest()==expected[f.name]
  rows.append(check_one(json.load(gzip.open(f))))
 assert len(rows)==len(expected)==100
 counts=collections.Counter()
 for r in rows:counts.update(r['counts'])
 out=dict(rows=rows,summary=dict(roots=len(rows),all_closure_replay_counts=counts,verified_portfolio_solved=sum(r['portfolio_solved'] for r in rows),matched_portfolio_mean=statistics.mean(r['matched_portfolio'] for r in rows),matched_portfolio_wins=sum(r['matched_portfolio']<r['incumbent'] for r in rows),closure_better_than_matched_portfolio=sum(r['closure']<r['matched_portfolio'] for r in rows),closure_worse_than_matched_portfolio=sum(r['closure']>r['matched_portfolio'] for r in rows),exhausted_closure_calls=sum(r['closure_calls']<20000 for r in rows),astar_generated=sum(r['astar_generated'] for r in rows),astar_expanded=sum(r['astar_expanded'] for r in rows),astar_inserted=sum(r['astar_inserted'] for r in rows),improvement_prefixes=[z['prefix'] for r in rows for z in r['improvements']]))
 (P/'audit.json').write_text(json.dumps(out,indent=2));print(out['summary'])
