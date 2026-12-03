"""Independent column-array Connect4 solver and complete sampled-path audit."""
import functools,gzip,json,time
from pathlib import Path
import numpy as np
P=Path(__file__).parent
EMPTY=((),)*7
def legal(b):return tuple(i for i,c in enumerate(b) if len(c)<6)
def move(b,c,t):
 assert c in legal(b);r=len(b[c]);bb=b[:c]+(b[c]+(t,),)+b[c+1:]
 for dc,dr in ((1,0),(0,1),(1,1),(1,-1)):
  count=1
  for sign in (-1,1):
   x,y=c+sign*dc,r+sign*dr
   while 0<=x<7 and 0<=y<len(bb[x]) and bb[x][y]==t:
    count+=1;x+=sign*dc;y+=sign*dr
  if count>=4:return bb,True
 return bb,False
def parse(s):
 b=EMPTY;t=1
 for ch in s:
  b,v=move(b,int(ch)-1,t);assert not v;t=-t
 return b,t
@functools.lru_cache(None)
def value(b,t):
 moves=legal(b)
 if not moves:return 0
 best=-1
 # Immediate wins first for efficient independent exact WDL.
 for c in moves:
  bb,w=move(b,c,t)
  if w:return 1
 for c in moves:
  bb,w=move(b,c,t);best=max(best,-value(bb,-t))
  if best==1:return 1
 return best
@functools.lru_cache(None)
def opponent(b,t):
 scores=[]
 for c in legal(b):
  bb,w=move(b,c,t);scores.append((1 if w else -value(bb,-t),c))
 best=max(q for q,c in scores);return min(c for q,c in scores if q==best)
def enumerate_all(b,t):
 out={}
 def rec(b,t,path):
  for c in legal(b):
   bb,w=move(b,c,t);p=path+str(c+1)
   if w or not legal(bb):out[p]=int(w);continue
   cc=opponent(bb,-t);bbb,v=move(bb,cc,-t);p+=str(cc+1)
   if v or not legal(bbb):out[p]=0
   else:rec(bbb,t,p)
 rec(b,t,'');return out
def summary(ids,out,paths,K):
 ix=ids[:K];y=out[:K];w={i for i,v in zip(ix,y) if v};f={i for i,v in zip(ix,y) if not v}
 return dict(n=len(ix),win=sum(y),first=next((i+1 for i,v in enumerate(y) if v),None),any=bool(w),uniqwin=len(w),uniqfail=len(f),repeatfail=len(y)-sum(y)-len(f),mixed=bool(w and f),moves=sum(len(paths[i]) for i in ix))
def main():
 st=time.monotonic();raw=json.load(gzip.open(P/'raw.json.gz','rt'));r=json.load((P/'result.json').open());scores={(x['index'],x['trial'],x['method'],x['budget']):x for x in r['summary']};roots={x['index']:x for x in r['roots']};count=proposals=moves=0;allout_exhaust=0
 for q in raw:
  root=roots[q['index']];b,t=parse(root['sequence']);assert value(b,t)==1
  ans=enumerate_all(b,t);assert len(ans)==len(q['paths'])==len(set(q['paths']));assert ans==dict(zip(q['paths'],q['out']));count+=len(ans)
  w=np.array(q['w']);assert np.allclose(w.sum(0),1);assert np.allclose((w*np.asarray(q['out'])[:,None]).sum(0),root['deterministic_q'])
  for run in q['runs']:
   for name,row in run['methods'].items():
    ids=row['ids'];out=row['out'];assert all(ans[q['paths'][i]]==y for i,y in zip(ids,out));proposals+=len(ids);moves+=sum(len(q['paths'][i]) for i in ids)
    if name=='allout':
     assert len(ids)==len(set(ids))
     if len(ids)<512:allout_exhaust+=1;assert len(ids)==int((w[:,0]>0).sum())
    if name=='failonly':
     fail=[i for i,y in zip(ids,out) if not y];assert len(fail)==len(set(fail))
    for K in (64,512):
     a=summary(ids,out,q['paths'],K);s=scores[(q['index'],run['trial'],name,K)];assert all(s[k]==v for k,v in a.items())
   a=run['methods']['allout'];b1=run['methods']['failonly'];i=next((i for i,v in enumerate(a['out']) if v),len(a['out']))
   assert a['ids'][:i+1]==b1['ids'][:i+1] and a['out'][:i+1]==b1['out'][:i+1]
 print('verified',count,proposals,moves,'opp_cache',opponent.cache_info(),'value_cache',value.cache_info(),'seconds',time.monotonic()-st,flush=True)
 (P/'verified.json').write_text(json.dumps(dict(independent_complete_paths=count,actual_proposals=proposals,physical_moves=moves,allout_exhausted_runs=allout_exhaust,independent_value_cache=str(value.cache_info()),independent_opponent_cache=str(opponent.cache_info()),seconds=time.monotonic()-st),indent=2)+'\n')
if __name__=='__main__':main()
