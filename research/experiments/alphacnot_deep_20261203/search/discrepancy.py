"""Limited discrepancy search over frozen greedy native path, no optimum input."""
from fresh import *
def batch_orig(w,roots):
 L,S,c,u=solve(w,roots,np.empty((len(roots),0),int));return L,S,c,u
def lds(w,roots,depth=1,maxnodes=400_000):
 # Explore exact candidate discrepancy prefixes of equal number of non-greedy moves.
 # A prefix is all previous actual moves up through its last non-greedy substitution.
 cache={};expanded=set();records=[];cur=[(int(s),[],int(j)) for j,s in enumerate(roots)];logical=0;unique=0;best=np.full(len(roots),99);bestseq=[None]*len(roots);budget_hit=False
 for k in range(depth+1):
  prefixes=cur
  if len(prefixes)>maxnodes:budget_hit=True;break
  cur=[];seen={};n=len(prefixes);active=np.ones(n,bool);states=np.array([s for s,_,_ in prefixes],np.uint32);paths=[seq.copy() for _,seq,_ in prefixes];seen_path=[set() for _ in prefixes];roots_idx=[i for _,_,i in prefixes]
  # Rollout each prefix greedy until identity/cycle/cap; then branch every *later* visited state.
  for step in range(16):
   ids=np.flatnonzero(active)
   if not len(ids):break
   gg=[]
   for i in ids:
    s=int(states[i]);j=roots_idx[i]
    if s==ROOT:
     L=len(paths[i]);
     if L<best[j]:a.verify(roots[j],paths[i]);best[j]=L;bestseq[j]=paths[i].copy()
     active[i]=False
    elif len(paths[i])>=16 or s in seen_path[i]:active[i]=False
    else:seen_path[i].add(s);gg.append(i)
   if not gg:break
   ids=np.array(gg,int);s=states[ids];logical+=len(s);new=np.array([v for v in np.unique(s) if int(v) not in cache],np.uint32)
   if len(new):
    for v,z in zip(new,a.forward(w,new).argmax(1)):cache[int(v)]=int(z)
   unique+=len(new);ac=np.array([cache[int(z)] for z in s],int);nn=a.moves(s)
   if k<depth:
    for l,i in enumerate(ids):
     for x in range(G):
      if x==ac[l]:continue
      j=roots_idx[i];seq=paths[i]+[x];z=int(nn[l,x]);key=(j,z)
      # same state with fewer total actions dominates for identical remaining policy and discrepancy count.
      # keep first min-length prefix per state, but do not prematurely discard shorter later path.
      if key in seen:
       at=seen[key]
       if len(seq)<len(cur[at][1]):cur[at]=(z,seq,j)
       continue
      seen[key]=len(cur);cur.append((z,seq,j))
      if len(cur)>maxnodes:break
     if len(cur)>maxnodes:break
   for l,i in enumerate(ids):paths[i].append(int(ac[l]));states[i]=nn[l,ac[l]]
  records.append(dict(depth=k,paths_evaluated=n,logical_calls=logical,unique_calls=unique,best=best.tolist(),best_actions=bestseq.copy(),candidates_next=len(cur)))
  print('depth',k,'prefixes',n,'best',best if len(best)<5 else {'mean':float(best.mean())},'logical',logical,'unique',unique,flush=True)
 return dict(layers=records,budget_hit=budget_hit)
def orbit(w,s):
 perms=list(itertools.permutations(range(N)));views=[s,inverse(s),transpose(s),transpose(inverse(s))];roots=np.array([conjugate([v],p)[0] for v in views for p in perms]);assert np.all(a.dist[roots]==a.dist[s]);L,S,c,u=solve(w,roots,np.empty((len(roots),0),int));rows=[]
 for i,(l,q) in enumerate(zip(L,S)):
  if l>=99:continue
  p=perms[i%120];v=i//120;seq=[a.ACT.index((p[x],p[y])) for x,y in (a.ACT[b] for b in q[:l])]
  # Row-action undo mapping: transpose and inverse both reverse sequence; transpose also exchanges control/target.
  if v&2:seq=[a.ACT.index((a.ACT[b][1],a.ACT[b][0])) for b in seq[::-1]]
  if v&1:seq=seq[::-1]
  a.verify(s,seq);rows.append(dict(orientation=i,length=int(l),actions=seq))
 return dict(best=int(min(L)),optimal=int((L==a.dist[s]).sum()),logical_calls=c,unique_calls=u,rows=rows)
def main():
 t=time.time();fresh=np.load(P/'fresh_roots.npy',allow_pickle=False);out={}
 for mode in ('inf','mix'):
  w,meta=a.b.read_checkpoint(a.R/f'trained_models/Card_5/identity-{mode}/alphacnot_5ALL_id.pkl',5);w=w['pi'];out[mode]={'all1':lds(w,fresh,1),'residual42':lds(w,fresh[42:43],3),'orbit42':orbit(w,fresh[42])}
  print(mode,'all1 optimal',sum(np.array(out[mode]['all1']['layers'][-1]['best'])==a.dist[fresh]),'orbit42',out[mode]['orbit42']['best'],out[mode]['orbit42']['optimal'],flush=True)
 (P/'discrepancy.json').write_text(json.dumps(dict(result=out,wall=time.time()-t),indent=2))
if __name__=='__main__':main()
