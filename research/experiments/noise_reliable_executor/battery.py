import argparse,hashlib,json,math,time
from pathlib import Path
import numpy as np
import scale
def encode(ch,raw,n):
 # External input bits and constant zero only. Internal nodes all NAND tags.
 B=len(raw);x=np.zeros((B,len(ch),3),'f');x[:,:n,0]=1-raw;x[:,:n,1]=raw;x[:,n,0]=1;x[:,n+1:,2]=1;return x
def build_mul():
 c,outs,_=scale.spec('mul',8,'carrysave',np.random.default_rng(1));ch=np.array(c.ch);outs=np.array(outs);N=65536
 a=np.arange(N,dtype=np.uint32)>>8;b=np.arange(N,dtype=np.uint32)&255
 raw=np.concatenate([(a[:,None]>>np.arange(8))&1,(b[:,None]>>np.arange(8))&1],1).astype('b')
 y=((a*b)[:,None]>>np.arange(16)&1).astype(bool)
 return ch,outs,raw,y,max(c.dep[o] for o in outs),16
def build_add(style):
 n=64;rng=np.random.default_rng(920111);c,outs,_=scale.spec('add',n,style,rng);ch=np.array(c.ch);outs=np.array(outs);A=[];B=[]
 for _ in range(32):
  A.append(scale.intbits(rng.integers(2,size=n)));B.append(scale.intbits(rng.integers(2,size=n)))
 for j in range(32):
  # Generated carry at bit offset, then 32–64-bit propagate chain.
  length=33+j;offset=(64-length)//2
  a=((1<<length)-1)<<offset;b=1<<offset
  if j%2==1:a,b=b,a
  A.append(a);B.append(b)
 raw=np.array([scale.bits(a,n)+scale.bits(b,n) for a,b in zip(A,B)],'b')
 y=np.array([scale.bits(a+b,n+1) for a,b in zip(A,B)],bool)
 return ch,outs,raw,y,max(c.dep[o] for o in outs),2*n
def build_dag(D):
 rng=np.random.default_rng(891112+D);c,_,_=scale.spec('dag',100000,f'{D}-16-0',rng);ch=np.array(c.ch);outs=np.arange(c.n+1,len(ch));raw=rng.integers(2,size=(4,c.n),dtype=np.int8);y=oracle(ch,raw,c.n)[:,outs]
 return ch,outs,raw,y,max(c.dep[o] for o in outs),c.n
def oracle(ch,raw,n):
 v=np.zeros((len(raw),len(ch)),bool);v[:,:n]=raw
 for i in range(n+1,len(ch)):
  a,b=ch[i];v[:,i]=~(v[:,a]&v[:,b])
 return v
def setup(ch,raw,n,w):
 x=encode(ch,raw,n);bx=x@w['obs']+w['bias'];ix=np.arange(n+1,len(ch));a,b=ch[ix].T;h=np.zeros((*x.shape[:2],len(w['bias'])),'f')
 return h,bx,ix,a,b
def decode(w,h,outs):
 z=h[:,outs]@w['out']+w['ob'];return z[...,1]>z[...,0]
def run_bank(w,bank,batch=128,timing=False,extended=4):
 ch,o,raw,y,D,n=bank;T=2*(D+1);N=len(raw);correct=bitscorrect=0;ext_correct=0;settled=[];ever=[];reg_count=[];last_wrong=[];flips=[];final_gate_error=0;actual_ticks=0;t0=time.time()
 for s in range(0,N,batch):
  rr=raw[s:s+batch];yy=y[s:s+batch];h,bx,ix,a,b=setup(ch,rr,n,w);B=len(rr);last=np.zeros(B,int);first=np.full(B,-1,int);prev=None;relapses=np.zeros(B,int);end=extended*(D+1) if timing else T
  for t in range(1,end+1):
   near=np.zeros_like(h);near[:,ix]=h[:,a]+h[:,b];h=np.tanh(h@w['self']+near@w['left']+bx)
   # Registered full score for exhaustive bank, actual each tick only for timing banks.
   if timing or t==T:
    pred=decode(w,h,o);ok=(pred==yy).all(1)
    if timing:
     first[(first<0)&ok]=t;last[~ok]=t
     if prev is not None:relapses+=prev&~ok
     prev=ok
    if t==T:correct+=int(ok.sum());bitscorrect+=int((pred==yy).sum());reg_count.extend(ok.tolist())
  if timing:
   ext_correct+=int(ok.sum());settled.extend(np.where(ok,last+1,-1).tolist());ever.extend(first.tolist());flips.extend(relapses.tolist());last_wrong.extend(last.tolist())
   vv=oracle(ch,rr,n);final_gate_error+=int((decode(w,h,ix)!=vv[:,ix]).sum())
  actual_ticks+=B*len(ch)*end
 H=hashlib.sha256(ch.tobytes()+o.tobytes()+raw.tobytes()+y.tobytes()).hexdigest()
 r=dict(n=N,correct=correct,bit_correct=bitscorrect,bit_total=y.size,depth=D,gates=len(ch)-n-1,outputs=len(o),registered_ticks=T,bank_sha256=H,node_ticks=actual_ticks,seconds=time.time()-t0)
 if timing:r.update(extended_ticks=end,extended_correct=ext_correct,first_correct=ever,first_persistent_correct=settled,relapses=flips,last_wrong=last_wrong,final_gate_errors=final_gate_error,registered_per_case=reg_count)
 return r
def main(a):
 old=json.loads(Path(a.policy).read_text());w={k:np.array(v,'f') for k,v in old['weights'].items()};start=time.time();mul=build_mul()
 # All 65,536 ordered pairs; no early stopping, every checkpoint.
 ev={'mul_exhaustive':run_bank(w,mul,batch=a.batch)}
 idx=np.random.default_rng(920222).choice(65536,32,replace=False);small=(mul[0],mul[1],mul[2][idx],mul[3][idx],mul[4],mul[5]);ev['mul_timing']=run_bank(w,small,batch=4,timing=True)
 for style in ('prefix','ripple'):ev['add_'+style]=run_bank(w,build_add(style),batch=4,timing=True)
 for depth in (10,100):ev[f'dag{depth}']=run_bank(w,build_dag(depth),batch=1,timing=True)
 keys=['mul_exhaustive','add_prefix','add_ripple','dag10','dag100'];passed=all(ev[k]['correct']==ev[k]['n'] for k in keys)
 result=dict(seed=old['seed'],width=old['width'],mode=old['mode'],parameters=old['parameters'],passed=passed,source_sha256=hashlib.sha256(Path(a.policy).read_bytes()).hexdigest(),eval=ev,seconds=time.time()-start)
 Path(a.out).write_text(json.dumps(result,separators=(',',':'))+'\n');print(old['seed'],old['width'],old['mode'],passed,ev['mul_exhaustive']['correct'],round(result['seconds'],2),flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--policy',required=True);p.add_argument('--out',required=True);p.add_argument('--batch',type=int,default=128);main(p.parse_args())
