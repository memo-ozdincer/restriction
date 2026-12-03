"""Frozen CNOT exact minimal gate count plus local neutral path audit."""
import collections,itertools,json,math,random,sys,time
from collections import defaultdict,deque
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent; SRC=P.parent.parent/'alchemy_compression';N=4;G=12;A=list(itertools.permutations(range(N),2));I=(1,2,4,8)

def move(s,g):
 i,j=A[g]; return tuple(v^s[i] if k==j else v for k,v in enumerate(s))
def matrix(w):
 s=I
 for g in w:s=move(s,g)
 return s
def bfs():
 d={I:0};q=deque([I])
 while q:
  s=q.popleft()
  for a in range(G):
   z=move(s,a)
   if z not in d:d[z]=d[s]+1;q.append(z)
 assert len(d)==20160;return d
W=[w for n in range(4) for w in itertools.product(range(G),repeat=n)];grp=defaultdict(list)
for w in W:grp[matrix(w)].append(w)
ALT={w:tuple(z for z in grp[matrix(w)] if z!=w) for w in W if w};SHORT={w:tuple(z for z in ALT[w] if len(z)<len(w)) for w in ALT};NEUT={w:tuple(z for z in ALT[w] if len(z)==len(w)) for w in ALT}

def nxt(w,e):
 i,n,z=e;return w[:i]+z+w[i+n:]
def windows(w):return [(i,n,w[i:i+n]) for n in (1,2,3) for i in range(len(w)-n+1)]
def edits(w,typ):
 lookup={'short':SHORT,'neutral':NEUT,'all':ALT}[typ]
 return [(i,n,z) for i,n,x in windows(w) for z in lookup[x] if len(w)-n+len(z)<=40]
def shorten(w):
 for i,n,x in windows(w):
  if SHORT[x]:return i,n,SHORT[x][0]
 return None

def pattern(w,e,left,right,mod,base):
 i,n,z=e;h=2166136261;labels={}
 def num(x):
  nonlocal h;h=((h^((x+1)&0xffffffff))*16777619)&0xffffffff
 def gate(g):
  s,d=A[g]
  for v in (s,d):
   if v not in labels:labels[v]=len(labels)
  num(labels[s]*4+labels[d])
 for g in w[max(0,i-left):i]:gate(g)
 num(20)
 for g in w[i:i+n]:gate(g)
 num(21)
 for g in z:gate(g)
 num(22)
 for g in w[i+n:i+n+right]:gate(g)
 return base+h%mod

def feats(w,e):
 if e is None:return [16,17,18,19,20,21]
 _,n,z=e;l=n*4+len(z)
 return [l,pattern(w,e,0,0,1024,32),pattern(w,e,2,0,2048,1056),pattern(w,e,0,2,2048,3104),pattern(w,e,2,2,8192,5152),13344+len(w)//4*16+l]

def compare(w,useful,policies,rng):
 ws=windows(w);scores={k:{e:sum(p[feats(w,e)]) for e in edits(w,'neutral')} for k,p in policies.items()};out=defaultdict(list);n=0
 for _ in range(64):
  cand=[]
  for j in range(32):
   i,m,z=rng.choice(ws)
   if ALT[z]:
    t=rng.choice(ALT[z]);e=i,m,t
    if len(t)==m:cand.append(e)
  u=np.array([e in useful for e in cand])
  if not u.any() or u.all():continue
  n+=1;out['uniform'].append(float(u.mean()))
  for k,v in scores.items():
   x=np.array([v[e] for e in cand]);x=np.exp(x-x.max());out[k].append(float(x[u].sum()/x.sum()))
 return dict(batches=n,prob={k:float(np.mean(v)) for k,v in out.items()} if n else {})

def main():
 t0=time.time();d=bfs();data=json.loads((SRC/'seed42.json').read_text());pol={a['name']:np.array(a['weights']) for a in data['arms']};out=[];rng=random.Random(945862)
 for row in map(json.loads,(SRC/'seed42.traces.jsonl').read_text().splitlines()):
  if row['label'] not in [a+'_final' for a in pol] or row['root_id']>=64:continue
  w=tuple(row['end']);root=tuple(row['root']);target=matrix(w);assert target==matrix(root);n=shorten(w);r=dict(arm=row['label'],root_id=row['root_id'],word=w,length=len(w),opt=d[target],immediate=n is not None)
  if n:
   r['witness']=[n];out.append(r);continue
  ne=edits(w,'neutral');use={e for e in ne if shorten(nxt(w,e)) is not None};r.update(neutral=len(ne),useful=len(use),useful_fraction=len(use)/len(ne) if ne else None)
  if use:
   e=sorted(use)[0];r['witness']=[e,shorten(nxt(w,e))];r['selection']=compare(w,use,pol,rng)
  else:
   seen={w};seen_first={w};count=0;witness=None;cens=False
   for e in ne:
    u=nxt(w,e)
    if u in seen_first:continue
    seen_first.add(u);seen.add(u);count+=1
    if count>3000:cens=True;break
    for ee in edits(u,'neutral'):
     v=nxt(u,ee)
     if v in seen:continue
     seen.add(v)
     sh=shorten(v)
     if sh is not None:witness=[e,ee,sh];break
    if witness:break
   r.update(witness=witness,depth2_seen=len(seen),censored=cens)
  if r.get('witness'):
   v=w
   for e in r['witness']:v=nxt(v,e);assert matrix(v)==target
   assert len(v)<len(w)
  out.append(r)
 (P/'plateau.json').write_text(json.dumps(dict(wall=time.time()-t0,opt_dist=collections.Counter(d.values()),rows=out),indent=2));print('n',len(out),'wall',time.time()-t0)
 for k in pol:
  x=[r for r in out if r['arm']==k+'_final'];p=[r for r in x if not r['immediate']];u=[r for r in p if r.get('useful')];s=[r for r in u if r['selection']['batches']];print(k,'len-opt',np.mean([r['length']-r['opt'] for r in x]),'plateau',len(p),'one-neutral',len(u),'two-neutral',sum(len(r.get('witness') or [])==3 for r in p),'no known',sum(not r.get('witness') for r in p),'select',[(a,np.mean([r['selection']['prob'][a] for r in s])) for a in ('uniform',*pol)] if s else [])
if __name__=='__main__':main()
