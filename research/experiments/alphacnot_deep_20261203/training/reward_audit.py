"""Frozen reward mismatch audit, objective DP across all shortest routes."""
from pathlib import Path
import sys,json,itertools,hashlib,numpy as np,math
P=Path(__file__).resolve().parent
OLD=P.parents[1]/'standard_discovery_20261203/circuits'
sys.path.insert(0,str(OLD))
from alpha5_access import moves,dist,state,mat,ROOT,ACT
G=20
M=np.fromfile('/tmp/alpha5_union.bin',dtype=np.uint32);roots=M[:100].copy();M=M[np.argsort(dist[M],kind='stable')];assert M[0]==ROOT
lookup={int(s):i for i,s in enumerate(M)}
D=dist[M].astype(int);success=moves(M);good=dist[success]==D[:,None]-1
T=np.asarray([[lookup[int(s)] if flag else 0 for s,flag in zip(ss,gg)] for ss,gg in zip(success,good)],dtype=int)
X=mat(M).reshape(-1,5,5);I=np.eye(5)
R={'hamming':-(X!=I).sum((1,2))/5,'column_excess':-np.maximum(X.sum(1)-1,0).sum(1)/5,'minus_one':-np.ones(len(X))}
gamma=.99
for r in R.values():r[0]=1
best={}
for name,r in R.items():
 v=np.zeros(len(M));a=np.full(len(M),-1,int)
 for d in range(1,int(D.max())+1):
  ids=np.flatnonzero(D==d);q=np.where(good[ids],r[T[ids]]+gamma*v[T[ids]],-np.inf);v[ids]=q.max(1);a[ids]=q.argmax(1)
 best[name]=(v,a)

def pack(rows):return sum(int(r)<<(5*i) for i,r in enumerate(rows))
def packmat(m):return pack([sum(int(b)<<j for j,b in enumerate(r)) for r in m])
def reward(s,name):
 if s==ROOT:return 1.
 if name=='minus_one':return -1.
 b=mat([s])[0].reshape(5,5)
 if name=='hamming':return -(b!=I).sum()/5
 return -float(np.maximum(b.sum(0)-1,0).sum())/5

def evalpath(root,actions):
 s=int(root);rw={k:0. for k in R};g=1.;ss=[]
 for a in actions:
  i,j=ACT[a];s^=((s>>(5*i))&31)<<(5*j);rs={k:reward(s,k) for k in R};ss.append(dict(s=state(s),distance=int(dist[s]),rewards=rs))
  for k in R:rw[k]+=g*rs[k]
  g*=gamma
 assert s==ROOT
 return rw,ss

def optimum_path(root,name):
 v,a=best[name];s=lookup[int(root)];path=[]
 while s:
  t=a[s];path.append(int(t));s=T[s,t]
 return path

pop=json.load(open(OLD/'alpha_mcts_population.json'))['rows'];raw=json.load(open(OLD/'alpha5_access.json'))['models'];out=[]
for rec in pop:
 i=rec['gold'];mode=rec['mode'];root=roots[i];assert int(root)==pack(raw[mode]['rows'][i]['state'])
 d=int(dist[root]);paths={'source_search':rec['actions'],'native_greedy':raw[mode]['rows'][i]['native_greedy']['actions'],'value_greedy':raw[mode]['rows'][i]['value_greedy']['actions']}
 for n in R:paths['best_shortest_'+n]=optimum_path(root,n)
 vals={n:evalpath(root,seq)[0] for n,seq in paths.items()};base={n:float(best[n][0][lookup[int(root)]]) for n in R}
 excess={n:{k:vals[n][k]-base[k] for k in R} for n in paths}
 out.append(dict(mode=mode,gold=i,distance=d,source_len=len(rec['actions']),best_shortest=base,returns=vals,delta_over_best_shortest=excess,paths=paths,states={n:evalpath(root,seq)[1] for n,seq in paths.items()} if i in [21,23] else {}))
summary={}
for mode in ['mix','inf']:
 rr=[r for r in out if r['mode']==mode];summary[mode]={}
 for route in ['source_search','native_greedy','value_greedy']:
  summary[mode][route]={}
  for reward_name in R:
   exceeds=[r['gold'] for r in rr if len(r['paths'][route])>r['distance'] and r['delta_over_best_shortest'][route][reward_name]>1e-8]
   summary[mode][route][reward_name]=dict(longer_exceeds_best_shortest=len(exceeds),gold_ids=exceeds,mean_delta=float(np.mean([r['delta_over_best_shortest'][route][reward_name] for r in rr])))
print(json.dumps(summary,indent=2));print([(r['gold'],r['mode'],r['source_len'],r['best_shortest'],r['returns']['source_search']) for r in out if r['gold'] in [21,23]])
(P/'reward_audit.json').write_text(json.dumps(dict(gamma=gamma,reward_hypotheses=list(R),summary=summary,rows=out),indent=2))
