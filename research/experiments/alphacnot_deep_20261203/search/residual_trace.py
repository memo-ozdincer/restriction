from fresh import *
def main():
 s=int(np.load(P/'fresh_roots.npy',allow_pickle=False)[42]);states=[s];seen={s};i=0
 while i<len(states):
  z=states[i];i+=1
  for q in a.moves([z])[0]:
   if int(a.dist[q])==int(a.dist[z])-1 and int(q) not in seen:states.append(int(q));seen.add(int(q))
 states=np.array(sorted(states,key=lambda q:(a.dist[q],q)),np.uint32);idx={int(q):i for i,q in enumerate(states)};d=a.dist[states].astype(int);T=np.array([[idx.get(int(q),i) for q in nn] for i,nn in enumerate(a.moves(states))]);out={}
 for mode in ['inf','mix']:
  w,meta=a.b.read_checkpoint(a.R/f'trained_models/Card_5/identity-{mode}/alphacnot_5ALL_id.pkl',5);l=a.forward(w['pi'],states);p=psoft(l,1);v,pre,gc,force,act,good=a.b.exact_dp(p,T,d)
  start=idx[s];n=start;K=3;seq=[];raw=[]
  while n:
   forced=bool(K and force[n,K]);a0=int(act[n,K]) if forced else int(np.argmax(np.where(good[n],p[n]*v[T[n],K],-1)));best=int(p[n].argmax());nn=T[n,a0];raw.append(dict(state=a.state(states[n]),gate=list(a.ACT[a0]),forced=forced,p=float(p[n,a0]),native_greedy_gate=list(a.ACT[best]),native_greedy_p=float(p[n,best]),chosen_logit=float(l[n,a0]),greedy_logit=float(l[n,best]),distance=int(d[n]),hamming_before=(int(states[n])^ROOT).bit_count(),hamming_after=(int(states[nn])^ROOT).bit_count()));seq.append(a0)
   K-=int(forced);n=nn
  a.verify(s,seq);L,S,_,_=solve(w['pi'],np.array([s],np.uint32),np.empty((1,0),int));assert L[0]<99;gs=S[0,:L[0]].tolist()
  def returns(seq):
   r=s;ret=0.;rr=[]
   for i,b in enumerate(seq):
    r=int(a.moves([r])[0,b]);reward=1. if r==ROOT else -(r^ROOT).bit_count()/N if mode=='inf' else -1.
    rr.append(reward);ret+=reward*(meta['config']['discount']**i)
   assert r==ROOT
   return dict(rewards=rr,discounted=ret)
  out[mode]=dict(root=a.state(s),native_q=v[start].tolist(),prefix=pre[start].tolist(),forced3=raw,forced3_return=returns(seq),greedy=gs,greedy_return=returns(gs),config=meta['config'])
 (P/'residual42_trace.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__': main()
