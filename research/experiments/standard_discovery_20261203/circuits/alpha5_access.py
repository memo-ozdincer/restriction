"""Exact frozen AlphaCNOT Gold5 diagnostic using precomputed full graph distances."""
import alpha_access as b
import numpy as np, json, hashlib, itertools, time
from pathlib import Path
P=b.P;R=b.R;N=5;ACT=list(itertools.permutations(range(N),2));G=len(ACT);ROOT=sum(1<<(i*N+i) for i in range(N));dist=np.memmap('/tmp/alpha5_dist.bin',mode='r',dtype=np.uint8);U=np.fromfile('/tmp/alpha5_union.bin',dtype=np.uint32);assert (dist!=255).sum()==9999360 and len(U)==len(set(U.tolist()));b.N=N;b.G=G

def moves(x):
 x=np.asarray(x,dtype=np.uint32);return np.stack([x^(((x>>(N*i))&31)<<(N*j)) for i,j in ACT],axis=-1)
def mat(x):return ((np.asarray(x,dtype=np.uint32)[:,None]>>np.arange(N*N,dtype=np.uint32))&1).astype(np.float32)
def state(s):return [(int(s)>>(N*i))&31 for i in range(N)]
def verify(s0,seq):
 rows=state(s0);truth=[sum(((r&x).bit_count()%2)<<i for i,r in enumerate(rows)) for x in range(1<<N)]
 for a in seq:
  i,j=ACT[a];truth=[v^(((v>>i)&1)<<j) for v in truth]
 assert truth==list(range(1<<N))
def forward(w,s):return np.concatenate([b.forward(w,mat(x)) for x in np.array_split(np.asarray(s),max(1,int(np.ceil(len(s)/512))))])
def trajectories(w,gold,which):
 # Network predictions only on actual visited states and, in value mode, their actual 20 neighbors; freeze all parameters.
 cur=np.array(gold,np.uint32);seen=[set() for _ in cur];seqs=[[] for _ in cur];states=[[] for _ in cur];status=['active']*len(cur)
 cache={}
 def eval_states(x):
  x=np.asarray(x,dtype=np.uint32);unique=np.unique(x);todo=[k for k in unique if int(k) not in cache]
  if todo:
   out=forward(w,todo)
   for k,v in zip(todo,out):cache[int(k)]=v
  return np.array([cache[int(k)] for k in x])
 for t in range(64):
  ids=[]
  for i,x in enumerate(cur):
   if status[i]!='active':continue
   if x==ROOT:status[i]='solved';continue
   if int(x) in seen[i]:status[i]='cycle';continue
   seen[i].add(int(x));ids.append(i)
  if not ids:break
  x=cur[ids];nn=moves(x);act=eval_states(x).argmax(1) if which=='pi' else eval_states(nn.ravel()).reshape(len(x),G).argmax(1)
  for i,a in zip(ids,act):states[i].append(state(cur[i]));seqs[i].append(int(a))
  cur[ids]=nn[np.arange(len(ids)),act]
 for i,x in enumerate(cur):
  if status[i]=='active':status[i]='solved' if x==ROOT else 'timeout'
  if status[i]=='solved':verify(gold[i],seqs[i])
 return [dict(status=s,actions=a,states=z) for s,a,z in zip(status,seqs,states)],len(cache)
def main():
 start=time.time();gold=U[:100].copy();assert len(set(gold))==100
 # U originally starts with 100 ordered roots; reorder identity first for the shared DP.
 ids=np.argsort(dist[U],kind='stable');states=U[ids];assert states[0]==ROOT;lookup={int(s):i for i,s in enumerate(states)};d=dist[states].astype(int);T=np.empty((len(states),G),int)
 for i,s in enumerate(states):
  for j,z in enumerate(moves([s])[0]):
   if dist[z]==d[i]-1:assert int(z) in lookup
   T[i,j]=lookup.get(int(z),i)
 gid=np.array([lookup[int(x)] for x in gold]);gh={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted((R/'Gold Matrices/Card_5').glob('*.npy'))};out={}
 for mode in ('mix','inf'):
  file=R/f'trained_models/Card_5/identity-{mode}/alphacnot_5ALL_id.pkl';w,m=b.read_checkpoint(file,5);logits=forward(w['pi'],states);zz=logits.astype(np.float64);p=np.exp(zz-zz.max(1,keepdims=True));p/=p.sum(1,keepdims=True);assert np.allclose(forward(w['pi'],gold[:10]),logits[gid[:10]],atol=2e-4,rtol=2e-4)
  v,pre,gc,force,act,good=b.exact_dp(p,T,d);gtrace,gcalls=trajectories(w['pi'],gold,'pi');vtrace,vcalls=trajectories(w['V'],gold,'V');greedy=np.array([len(r['actions']) if r['status']=='solved' else -1 for r in gtrace]);vg=np.array([len(r['actions']) if r['status']=='solved' else -1 for r in vtrace]);summary=dict(n=100,optimal_mean=float(v[gid,0].mean()),optimal_median=float(np.median(v[gid,0])),forced_mean=v[gid].mean(0).tolist(),prefix_mean=pre[gid].mean(0).tolist(),forced_at_least90=[int((v[gid,k]>=.9).sum()) for k in range(4)],native_solved=int((greedy>=0).sum()),native_opt=int((greedy==d[gid]).sum()),value_solved=int((vg>=0).sum()),value_opt=int((vg==d[gid]).sum()),greedy_overrides={str(k):int((gc[gid]==k).sum()) for k in range(13)},greedy_network_states=gcalls,value_network_states=vcalls)
  rows=[]
  for j in range(100):
   i=gid[j];rr=dict(gold=j,state=state(states[i]),distance=int(d[i]),native=v[i].tolist(),prefix=pre[i].tolist(),greedy_overrides=int(gc[i]),native_greedy=gtrace[j],value_greedy=vtrace[j]);k=2;s=i;seq=[];path=[]
   while s:
    if k and force[s,k]:a=int(act[s,k]);k-=1;forced=True
    else:a=int(np.argmax(np.where(good[s],p[s]*v[T[s],k],-1)));forced=False
    path.append(dict(state=state(states[s]),action=list(ACT[a]),p=float(p[s,a]),forced=forced,distance=int(d[s])));seq.append(a);s=T[s,a];assert len(seq)<=d[i]
   verify(gold[j],seq);rr['adaptive2']=path;rows.append(rr)
  out[mode]=dict(meta=m,summary=summary,rows=rows);print(mode,summary,flush=True)
 (P/'alpha5_access.json').write_text(json.dumps(dict(revision='d7107c5b3aee45b0d807260dca3f27dcb3b9a6a3',full_graph=9999360,max_distance=int(dist[dist!=255].max()),distance_sha256=hashlib.sha256(Path('/tmp/alpha5_dist.bin').read_bytes()).hexdigest(),union_sha256=hashlib.sha256(U.tobytes()).hexdigest(),union_states=len(U),gold_sha=gh,models=out,wall=time.time()-start),indent=2))
if __name__=='__main__':main()
