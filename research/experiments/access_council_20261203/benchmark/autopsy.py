from census import *
top='L';x=np.load(P/'L_raw.npz');M=x['matrix'];D=x['distance'];T=x['T'];ids=x['frames'];am=x['action_map'];starved=x['starved'];A=legal(4,top);G=len(A);w,meta=load(4,top)
logits=np.concatenate([b.forward(w,v.reshape(len(v),-1).astype('f')) for v in np.array_split(M,32)])
frame_count=len(ids);results={}
def qdp(p):
 q=np.zeros(len(M));q[0]=1
 for d in range(1,int(D.max())+1):
  rr=np.flatnonzero(D==d);nx=T[rr];q[rr]=(p[rr]*q[nx]*(D[nx]==d-1)).sum(1)
 return q
for temp in (1,2,4,8):
 p0=psoft(logits,temp);pm=np.zeros((frame_count,len(M),2*G))
 for i in range(frame_count):pm[i,:,am[i]]=p0[ids[i]].T
 p=pm.mean(0);q=qdp(p);qq=np.zeros(len(M));qq[0]=1;best_a=np.zeros(len(M),int);bestframe=np.zeros(len(M),int);
 for d in range(1,int(D.max())+1):
  rr=np.flatnonzero(D==d);nx=T[rr];desc=D[nx]==d-1;val=pm[:,rr]*qq[nx][None]*desc[None];win=val.sum(2).argmax(0);qq[rr]=val.sum(2)[win,np.arange(len(rr))]
 # Exact maximum single path product under mixture; no oracle in ordinary controls.
 v=np.zeros(len(M));v[0]=1;a=np.zeros(len(M),int)
 for d in range(1,int(D.max())+1):
  rr=np.flatnonzero(D==d);nx=T[rr];z=p[rr]*v[nx]*(D[nx]==d-1);a[rr]=z.argmax(1);v[rr]=z.max(1)
 # Uniform first 1/2 gates followed by actual same fixed frame policy.
 fs=dp(pm,T,D);prefix=[]
 for n in (1,2):
  cur=fs.copy()
  for _ in range(n):
   nxt=cur[:,T]*(D[T]==D[:,None]-1)[None]
   z=np.zeros_like(cur)
   for f in range(frame_count):z[f]=nxt[f][:,am[f]].mean(1)
   cur=z;cur[:,0]=1
  prefix.append(cur.mean(0)[starved].tolist())
 # One uniform distractor at specified fixed depth along each original static policy.
 forced=np.zeros((frame_count,len(M),int(D.max()+1)));forced[:,0,0]=1
 for d in range(1,int(D.max())+1):
  rr=np.flatnonzero(D==d);nx=T[rr];desc=D[nx]==d-1
  for f in range(frame_count):
   forced[f,rr,0]=(fs[f,nx][:,am[f]]*desc[:,am[f]]).mean(1)
   for depth in range(1,d):forced[f,rr,depth]=(pm[f,rr]*forced[f,nx,depth-1]*desc).sum(1)
 rows=[]
 for root in starved:
  path=[];cur=int(root)
  while cur:
   z=int(a[cur]);legal=np.flatnonzero(D[T[cur]]==D[cur]-1);path.append(dict(state=cur,dist=int(D[cur]),action=z,legal_optimal=legal.tolist(),optimal_mass_each_frame=pm[:,cur][:,legal].sum(1).tolist(),chosen_p=p[cur,z],chosen_p_each_frame=pm[:,cur,z].tolist(),oracle_frame_q=qq[cur],dynamic_q=q[cur]));cur=int(T[cur,z])
  ok,seq=verify(M[root],[r['action'] for r in path],A);assert ok
  rows.append(dict(root=int(root),path=path,verified_seq=seq,uniform_anywhere_depth_q=forced[:,root,:D[root]].mean(0).tolist(),uniform_anywhere_random_depth_q=float(forced[:,root,:D[root]].mean()),oracle_frame_q=float(qq[root])))
 results[temp]=dict(prefix1=prefix[0],prefix2=prefix[1],rows=rows)
 print('T',temp,'root',int(starved[0]),'q',q[starved[0]],'oracle-frame-q',qq[starved[0]],'uniform prefix',prefix,'force any',rows[0]['uniform_anywhere_depth_q'],flush=True)
(P/'autopsy.json').write_text(json.dumps(results,indent=2))
