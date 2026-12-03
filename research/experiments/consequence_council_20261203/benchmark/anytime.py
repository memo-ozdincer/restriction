import gzip,json,itertools,statistics
from pathlib import Path
P=Path(__file__).resolve().parent
A=list(itertools.permutations(range(8),2));I=sum(1<<(9*i) for i in range(8))
def pack(m):return sum(int(m[i][j])<<(8*i+j) for i in range(8) for j in range(8))
def mv(s,a):
 i,j=A[a];return s^(((s>>(8*i))&255)<<(8*j))
def tr(s):
 return sum(((s>>(8*i+j))&1)<<(8*j+i) for i in range(8) for j in range(8))
def inv(s):
 a=[(s>>(8*i))&255 for i in range(8)];b=[1<<i for i in range(8)]
 for i in range(8):
  j=next(j for j in range(i,8) if a[j]>>i&1);a[i],a[j]=a[j],a[i];b[i],b[j]=b[j],b[i]
  for k in range(8):
   if k!=i and a[k]>>i&1:a[k]^=a[i];b[k]^=b[i]
 return sum(x<<(8*i) for i,x in enumerate(b))
def frame(s,k,p):
 if k in (1,3):s=inv(s)
 if k in (2,3):s=tr(s)
 q=[p.index(i) for i in range(8)];return sum(((s>>(8*q[i]+q[j]))&1)<<(8*i+j) for i in range(8) for j in range(8))
def curves(waves,initial,logical_expected,unique_expected):
 cache=set();best=initial;events=[(0,0,best)];logical=0
 for w in waves:
  ss=[x[0] for x in w];lens=[len(x[1]) for x in w]
  for s,pa,success,total in w:
   if not pa and success:assert s==I
  for t in range(max(lens,default=0)):
   active=[j for j,x in enumerate(w) if t<len(x[1])]
   # The original runner evaluates the complete missing-input batch before executing any action.
   cache.update(ss[j] for j in active);logical+=len(active)
   for j in active:
    start,path,solved,total=w[j]
    ss[j]=mv(ss[j],path[t])
    if solved and t+1==len(path):
     assert ss[j]==I
     if total<best:best=total;events.append((len(cache),logical,best))
 assert len(cache)==unique_expected and logical==logical_expected,(len(cache),unique_expected,logical,logical_expected)
 return events
def at(events,u):return min(z for uu,l,z in events if uu<=u)
out=[]
for f in sorted((P/'remote_runs').glob('*.json.gz')):
 d=json.load(gzip.open(f));s=pack(d['root']);cl=d['closure'];po=d['portfolio'];inc=len(d['incumbent']);cw=[];w=[]
 for r in cl['raw']:
  if 'wave' in r:cw.append(w);w=[]
  else:w.append((r['start'],r['tail'],r['status']=='solved',r.get('total',1000)))
 pw=[]
 for i in range(0,len(po['raw']),128):
  w=[(frame(s,z['k'],z['p']),z['tail'],z['status']=='solved',z.get('total',1000)) for z in po['raw'][i:i+128]];pw.append(w)
 ce=curves(cw,inc,cl['calls'],cl['unique']);pe=curves(pw,inc,po['calls'],po['unique']);assert ce[-1][2]==len(cl['best']) and pe[-1][2]==len(po['best'])
 out.append(dict(id=d['id'],inc=inc,ce=ce,pe=pe,cl_unique=cl['unique'],po_unique=po['unique'],matched_cl=at(ce,cl['unique']),matched_po=at(pe,cl['unique'])))
stats={}
for u in (1000,2000,4000,8000,16000,20000):
 c=[at(r['ce'],u) for r in out];p=[at(r['pe'],u) for r in out];stats[u]=dict(closure_mean=statistics.mean(c),portfolio_mean=statistics.mean(p),closure_wins=sum(a<r['inc'] for a,r in zip(c,out)),portfolio_wins=sum(a<r['inc'] for a,r in zip(p,out)),closure_better=sum(a<b for a,b in zip(c,p)),portfolio_better=sum(a>b for a,b in zip(c,p)))
matched=dict(cl_mean=statistics.mean(r['matched_cl'] for r in out),po_mean=statistics.mean(r['matched_po'] for r in out),cl_wins=sum(r['matched_cl']<r['inc'] for r in out),po_wins=sum(r['matched_po']<r['inc'] for r in out),cl_better=sum(r['matched_cl']<r['matched_po'] for r in out),po_better=sum(r['matched_cl']>r['matched_po'] for r in out))
(P/'anytime.json').write_text(json.dumps(dict(stats=stats,matched=matched,rows=out),indent=2));print(stats,matched)
