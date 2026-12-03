from eqcliff import *
d=np.load(R/'data/1003_tableaus/paper_dataset_tableaus.npz',allow_pickle=False);e=json.load(open(P/'eqcliff.json'));ids=np.array([x['id'] for x in e['baseline'][0]['rows']]);tar=d['targets'][ids].astype(np.uint8);cost=d['true_optimal_costs'][ids];rng=np.random.default_rng(248201);limit=e['summaries']['baseline_local']['calls']-e['summaries']['baseline']['calls'];assert limit==51425
out={};now=time.monotonic()
for temp in (1,4):
 rec=e['temp4'].copy() if temp==4 else [];calls=sum(a['calls'] for a in rec)
 while calls<limit:
  arm=len(rec);inverse=bool(arm%2);roots=np.array([inv(t) if inverse else t for t in tar],np.uint8);s=roots.copy();done=np.all(s==I,axis=(1,2));seq=[[] for _ in s];used=0
  for tick in range(512):
   ii=np.flatnonzero(~done)
   if not len(ii) or calls+used==limit:break
   if len(ii)>limit-calls-used:ii=np.sort(rng.choice(ii,limit-calls-used,replace=False))
   if time.monotonic()-now>300:raise TimeoutError
   z=forward(s[ii]).astype('d')/temp;used+=len(ii);p=np.exp(z-z.max(1,keepdims=True));p/=p.sum(1,keepdims=True);a=(rng.random(len(ii))[:,None]>p.cumsum(1)).sum(1).clip(0,len(ACT)-1);s[ii]=s[ii]@G[a]%2
   for k,act in zip(ii,a):seq[k].append(int(act))
   done[ii]=np.all(s[ii]==I,axis=(1,2))
  rr=[]
  for j,(root,actions) in enumerate(zip(roots,seq)):
   if done[j]:
    orig=actions[::-1] if inverse else actions
    assert np.array_equal(tar[j]@prod(orig)%2,I);cz=sum(x>=2*N for x in orig);assert cz>=cost[j]
   else:orig=None;cz=None
   rr.append(dict(id=int(ids[j]),name=str(d['names'][ids[j]]),reference=int(cost[j]),solved=bool(done[j]),cz=cz,actions=actions,original_actions=orig,inverse=inverse))
  calls+=used;rec.append(dict(arm=arm,calls=used,rows=rr));print(temp,arm,calls,'solved',sum(done),flush=True)
 arm=e['baseline']+rec;best=[min([a['rows'][j]['cz'] for a in arm if a['rows'][j]['solved']],default=999) for j in range(len(ids))]
 out[str(temp)]=dict(summary=dict(exact=int((np.array(best)==cost).sum()),solved=int((np.array(best)<999).sum()),best=best,calls=int(calls+e['summaries']['baseline']['calls'])),records=rec)
 print(temp,out[str(temp)]['summary'],flush=True)
(P/'eqcliff_budget.json').write_text(json.dumps(out,indent=2))
