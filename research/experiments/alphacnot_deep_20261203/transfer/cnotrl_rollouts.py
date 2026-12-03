from cnotrl import *
r=json.load(open(P/'cnotrl.json'))['full8-exact-GL3']['rows'];roots=np.array([x['state'] for x in r],np.uint64);dist=np.array([x['distance'] for x in r]);rng=np.random.default_rng(78234);ACTN=np.asarray(ACT);allresults={}
for mode,reps in [('greedy',1),('native',100)]:
 s=np.repeat(roots,reps);d=np.repeat(dist,reps);lenout=np.zeros(len(s),int);finished=s==I;trajectories=[[] for _ in s]
 for t in range(64):
  ids=np.where(~finished)[0];
  if not len(ids):break
  z=forward(s[ids]);p=np.exp(z-z.max(1,keepdims=True));p/=p.sum(1,keepdims=True);a=p.argmax(1) if mode=='greedy' else (rng.random(len(ids))[:,None]>p.cumsum(1)).sum(1).clip(0,55);co,ta=ACTN[a].T;co=co.astype(np.uint64);ta=ta.astype(np.uint64);s[ids]^=((s[ids]>>(8*co))&255)<<(8*ta);lenout[ids]+=1;finished[ids]=s[ids]==I
  for i,aa in zip(ids,a):trajectories[i].append(int(aa))
 assert np.all(lenout[finished]>=d[finished]);best=np.where(finished,lenout,999).reshape(len(roots),reps).min(1);rows=[]
 for i,root in enumerate(roots):
  seq=trajectories[i*reps+int(np.argmin(np.where(finished,lenout,999).reshape(len(roots),reps)[i]))];
  if best[i]<999:verify(int(root),[ACT[j] for j in seq]);
  rows.append(dict(state=int(root),exact=int(dist[i]),best=int(best[i]),solved=int(finished.reshape(len(roots),reps)[i].sum()),best_actions=[ACT[j] for j in seq]))
 allresults[mode]=dict(roots_solved=int((best<999).sum()),roots_optimal=int((best==dist).sum()),mean_excess_success=float((best-dist)[best<999].mean()),rows=rows);print(mode,{k:v for k,v in allresults[mode].items() if k!='rows'})
(P/'cnotrl_rollouts.json').write_text(json.dumps(allresults,indent=2))
