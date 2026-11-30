import sys,json,hashlib
from pathlib import Path
from collections import defaultdict,Counter
import numpy as np
P=Path(__file__).resolve().parent; C=P.parent/'revival_theory'
sys.path.insert(0,str(C))
import run_h12 as c
def states(root,acts):
 s=[root]
 for a in acts:s.append(int(c.T[s[-1],a]))
 return s
def erase(st,ac):
 path=[st[0]];seen={st[0]:0};edges=[];ids=[]
 for i,(s,a) in enumerate(zip(st[1:],ac)):
  if s in seen:
   k=seen[s]
   for rem in path[k+1:]:del seen[rem]
   del path[k+1:];del edges[k:];del ids[k:]
  else:
   seen[s]=len(path);path.append(s);edges.append(a);ids.append(i)
 return path,edges,ids
def main():
 c.setup();results=[]
 for seed in range(42,46):
  for arm in json.loads((C/'results_h12'/f'seed{seed}.json').read_text())['results']:
   if arm['arm']=='ordinary':continue
   firstzero={};firstpos=set();rows=[]
   for e in arm['events']:
    time,root,depth,state,wins,age,score,drift,prior,pr,suf=e
    key=root,depth,state
    assert len(pr)==depth and states(root,pr)[-1]==state
    if not wins:
     firstzero.setdefault(key,time);continue
    assert c.replay(root,pr+suf)
    if key in firstpos:continue
    firstpos.add(key)
    ps=states(root,pr);full=states(root,pr+suf)
    ep,ea,ei=erase(ps,pr);fp,fa,fi=erase(full,pr+suf)
    matured=key in firstzero and firstzero[key]<time
    rows.append(dict(root=root,depth=depth,state=state,matured=matured,zero_time=firstzero.get(key),win_time=time,wins=wins,simple_prefix=len(ea),simple_full=len(fa),preserved=sum(i<depth for i in fi),prefix=pr,suffix=suf,simple_actions=fa,rootdist=int(c.D[root]),statedist=int(c.D[state]),prefix_returns_to_root=state==root))
   results.append(dict(arm=arm['arm'],seed=seed,rows=rows))
 (P/'cnot_audit.json').write_text(json.dumps(results,separators=(',',':')))
if __name__=='__main__':main()
