import argparse,json,math,time,hashlib
from pathlib import Path
import numpy as np,torch
import run as r
HERE=Path(__file__).resolve().parent
def independent(f,p):
 # Pure Python reference on every node; p<=256, n<=1024. Use inverse-permutation validation too.
 y=np.empty_like(f)
 for i,row in enumerate(f):
  for j in range(len(row)):
   x=j
   for _ in range(p):x=int(row[x])
   y[i,j]=x
 return y
def metrics(pa,y,ids):
 ok=pa==y;wrong=~ok;aa=np.take_along_axis(ids,pa,1);bb=np.take_along_axis(ids,y,1);xor=aa^bb;hd=np.zeros_like(xor)
 for j in range(r.K):hd+=(xor>>j)&1
 return dict(n=len(y),whole=int(ok.all(1).sum()),nodes=int(ok.sum()),total_nodes=int(ok.size),wrong_hamming_hist=np.bincount(hd[wrong],minlength=r.K+1).tolist(),nonpermutations=int(sum(len(np.unique(a))!=len(a) for a in pa)))
def model(folder,arch):
 m=r.Model(arch);m.load_state_dict(torch.load(folder/'final.pt',weights_only=True)['model'],strict=True);m.eval();return m
@torch.no_grad()
def evaluate(m,ids,f,y,p,bs):
 T=int(math.log2(p));N,n=f.shape;native=[];fresh=[];decoded=[];native_trace=[];fresh_trace=[];nt=rt=0.;perms=np.zeros(T+1,dtype=np.int64)
 for i in range(0,N,bs):
  ii=ids[i:i+bs];ff=f[i:i+bs];x=torch.from_numpy(r.xbits(ii,ff));start=time.perf_counter();a=m(x,T,trace=True).argmax(-1).numpy();nt+=time.perf_counter()-start
  native.append(a[:,-1])
  if i<8:native_trace.append(a[:min(8-i,len(a))])
  start=time.perf_counter();g=m(x,0).argmax(-1).numpy();decoded.append(g);ts=[g.copy()] if i<8 else None
  perms[0]+=sum(len(np.unique(q))!=n for q in g)
  for t in range(1,T+1):
   g=m(torch.from_numpy(r.xbits(ii,g)),1).argmax(-1).numpy();perms[t]+=sum(len(np.unique(q))!=n for q in g)
   if ts is not None:ts.append(g.copy())
  rt+=time.perf_counter()-start;fresh.append(g)
  if ts is not None:fresh_trace.append(np.stack(ts,1)[:min(8-i,len(g))])
 a=np.concatenate(native);b=np.concatenate(fresh);first=np.concatenate(decoded)
 st=time.perf_counter();seq=r.powseq(first,p);seqt=time.perf_counter()-st
 st=time.perf_counter();jump=r.powjump(first,p);jumpt=time.perf_counter()-st
 assert np.array_equal(seq,jump)
 D=r.W;enc=N*n*30*D;dec=N*(2*n*D*D+n*n*D);block=N*(8*n*D*D+2*n*n*D)
 res=dict(native=metrics(a,y,ids),refreshed=metrics(b,y,ids),learned_input_classical_sequential=metrics(seq,y,ids),decoded_input=metrics(first,f,ids),nonpermutation_counts_refresh_per_tick=perms.tolist(),
  native_trace_wall_s=nt,refresh_wall_s=rt,learned_seq_after_decoder_wall_s=seqt,learned_jump_after_decoder_wall_s=jumpt,
  logical_counts=dict(block_node_ticks=N*n*T,block_attention_pairs=N*n*n*T,readout_pairs=N*n*n*(T+1),native_encoder_node_calls=N*n,refresh_encoder_node_calls=N*n*(T+1),native_trace_MACs=enc+dec*(T+1)+block*T,native_finalonly_MACs=enc+dec+block*T,refresh_MACs=(enc+dec)*(T+1)+block*T,learned_seq_index_reads=N*n*p,learned_jump_index_reads=N*n*T))
 return res,dict(native=a,refreshed=b,decoded=first,learned_seq=seq,native_trace=np.concatenate(native_trace),refresh_trace=np.concatenate(fresh_trace))

def main():
 ar=argparse.ArgumentParser();ar.add_argument('--model',required=True);a=ar.parse_args();torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
 folder=HERE/a.model;m=model(folder,a.model.rsplit('-',1)[0]);out={};raw={};starttime=time.time()
 for n,p in ((128,64),(256,64),(256,128),(1024,256)):
  rng=np.random.default_rng(773014+n*100+p);ids,f,y=r.gen(rng,128,n,p,cycle=True);g=f.copy()
  for i in range(len(f)):
   a,b=rng.choice(n,2,replace=False);g[i,[a,b]]=g[i,[b,a]]
  yy=r.powseq(g,p);mask=(y!=yy).any(1)
  assert mask.all(),(n,p,mask.sum())
  ii,ff,yr=r.gen(np.random.default_rng(773015+n*100+p),128,n,p,cycle=False)
  key=f'{n}-{p}';parts={}
  for kind,I,F,Y in [('cycle',ids,f,y),('rewired',ids,g,yy),('random',ii,ff,yr)]:
   # Independent oracle using vectorized sequential gather vs repeated squaring. Exact explicit Python spot below.
   s=time.perf_counter();true=r.powseq(F,p);seq_t=time.perf_counter()-s;s=time.perf_counter();q=r.powjump(F,p);jump_t=time.perf_counter()-s
   assert np.array_equal(Y,true) and np.array_equal(Y,q) and np.array_equal(Y[:2],independent(F[:2],p))
   res,rr=evaluate(m,I,F,Y,p,bs=8 if n<=256 else 2);res['classical']=dict(verified_all=True,seq_wall_s=seq_t,jump_wall_s=jump_t,seq_index_reads=int(len(F)*n*p),jump_index_reads=int(len(F)*n*T if (T:=int(math.log2(p))) else 0))
   parts[kind]=res;prefix=key+'-'+kind
   for k,v in dict(ids=I,f=F,y=Y,**rr).items():raw[prefix+'_'+k]=v
   print(folder.name,prefix,'native',res['native']['whole'],'refresh',res['refreshed']['whole'],'learned-hybrid',res['learned_input_classical_sequential']['whole'],'time',round(time.time()-starttime,1),flush=True)
  cf={}
  for k in ('native','refreshed','learned_seq'):
   a1=raw[key+'-cycle_'+k];b1=raw[key+'-rewired_'+k];cf[k]=int(((a1==y).all(1)&(b1==yy).all(1)).sum())
  parts['paired_both_exact']=cf;out[key]=parts
  # Incremental save after each fully verified size
  (folder/'refresh_scale.json').write_text(json.dumps(out,indent=2)+'\n');np.savez_compressed(folder/'refresh_scale.npz',**raw)
if __name__=='__main__':main()
