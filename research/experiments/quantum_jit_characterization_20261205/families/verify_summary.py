import collections,itertools as it,gzip,json
from pathlib import Path
def rows(name):
 p=Path(name)
 f=p.open('rt') if p.exists() else gzip.open(str(p)+'.gz','rt')
 with f: return [x.split() for x in f]
def classify(n,mask):
 E={e for k,e in enumerate(it.combinations(range(n),2)) if mask>>k&1};C=set(it.combinations(range(n),2))-E
 unseen=set(range(n));parts=[]
 while unseen:
  S={unseen.pop()}
  for _ in range(n):
   for a,b in C:
    if a in S or b in S:S.update((a,b))
  unseen-=S
  deg=[sum(v in e for e in C) for v in S]
  parts.append(('clique' if all(x==len(S)-1 for x in deg) else 'C5' if len(S)==5 and all(x==2 for x in deg) else 'other',len(S)))
 degree=sorted(sum(v in e for e in E) for v in range(n))
 return all(p[0]!='other' for p in parts) or (n==4 and degree==[1,1,2,2]),degree,parts
out={}
for name in ('results.txt','results8.txt','local9.txt'):
 r=rows(name)
 if name=='results.txt':r=[x for x in r if x[2].startswith('atlas')]
 for x in r:
  n,mask=map(int,x[:2]);expected,degree,_=classify(n,mask)
  actual=x[3] in ('pass','proved')
  if x[3]=='no2':assert degree==[2]*n or degree==[1,1]+[2]*(n-2)
  assert actual==expected,(x,expected)
 out[name]=dict(count=len(r),outcomes=dict(collections.Counter(x[3] for x in r)))
for name in ('minimum7.txt','minimum8.txt'):
 r=rows(name);out[name]=dict(collections.Counter(int(x[5]) for x in r if x[3]=='fail'))
for name in ('local8.txt','local9.txt'):
 r=rows(name);out[name+'_no2']=[dict(graph=x[2],mask=int(x[1]),degree=classify(int(x[0]),int(x[1]))[1]) for x in r if x[3]=='no2']
r=rows('anticipation7.txt');out['anticipation7']=dict(collections.Counter(int(x[3]) for x in r));out['anticipation7_max']=[x for x in r if int(x[3])==10]
Path('summary.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
