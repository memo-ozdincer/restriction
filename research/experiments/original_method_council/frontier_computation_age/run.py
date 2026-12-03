import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['VECLIB_MAXIMUM_THREADS']='1'
import sys,json,hashlib,time,gzip
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;S=P.parent.parent/'latent_block_schedule_20261202';sys.path.insert(0,str(S));import audit as aa;import base_audit as a
N=256

def table(x):
 f=np.full((len(x),16),-1,int);f[np.arange(len(x))[:,None],x[:,1:,:16].argmax(2)]=x[:,1:,16:32].argmax(2);return f

def fixed(x,key):
 z=x.copy();keys=x[:,1:,:16].argmax(2);vals=x[:,1:,16:32].argmax(2)
 for i,k in enumerate(key):
  u=int(np.flatnonzero(keys[i]==k)[0])+1;v=int(np.flatnonzero(vals[i]==k)[0])+1
  z[i,[u,v],16:32]=z[i,[v,u],16:32]
 assert np.array_equal(table(z)[np.arange(len(x)),key],key)
 return z

def run(w,x,z,h,cut,L,cycle):
 q=a.linear(w,x[:,:1],'enc');r=a.linear(w,x[:,1:],'enc');rr=a.linear(w,z[:,1:],'enc');out=[]
 for t in range(h+L):
  rows=rr if not cycle and cut<=t<cut+L else r;q=a.block(w,q,np.concatenate((q,rows),1));out.append(a.linear(w,a.norm(w,q[:,0],'final'),'out').argmax(-1))
 return np.stack(out,1)

def truth(x,z,h,cut,L,cycle):
 f,g=table(x),table(z);q=x[:,0,:16].argmax(1);out=[]
 for t in range(h+L):q=(g if not cycle and cut<=t<cut+L else f)[np.arange(len(x)),q];out.append(q.copy())
 return np.stack(out,1)

def main():
 t0=time.time();rows=[];raw=[];banks=[]
 for n,h,cut in [(8,4,1),(16,11,3)]:
  x,y=aa.bank(n,h,'long',N,6);z=fixed(x,y[:,cut-1]);cases=[('base',0,False),('cycle',n,True)]+[(f'fixed-{L}',L,False) for L in (1,2,4,8,16)];yy={k:truth(x,z,h,cut,L,c) for k,L,c in cases};assert np.array_equal(yy['base'],y)
  for k,L,c in cases:assert np.array_equal(yy[k][:,cut+L:],y[:,cut:]) and np.array_equal(yy[k][:,cut+L-1],y[:,cut-1])
  bank=f'{n}-{h}-{cut}';banks.append(dict(bank=bank,start=x[:,0,:16].argmax(1).tolist(),functions=table(x).tolist(),fixed=table(z).tolist(),truth={k:v.tolist() for k,v in yy.items()}))
  for p in sorted((S/'trajectory/results/pointer').glob('*.json')):
   ref=json.loads(p.read_text());weights=a.load_pt(p.with_suffix('.pt'))
   for tick in (0,600):
    w=weights['t'+str(tick)];assert a.digest(w)==ref['hashes']['t'+str(tick)];pred={k:np.concatenate([run(w,x[ix],z[ix],h,cut,L,c) for ix in np.array_split(np.arange(N),4)]) for k,L,c in cases};native=np.concatenate([aa.forward(w,xx,h,'rotate0') for xx in np.array_split(x,4)]).argmax(-1);assert np.array_equal(native,pred['base']);base=(native==y).all(1);stats={}
    for k,L,c in cases:
     v=pred[k];tt=yy[k];end=v[:,cut+L-1]==tt[:,cut+L-1];suffix=(v[:,cut+L:]==tt[:,cut+L:]).all(1);scope=base&end;stats[k]=dict(endpoint_correct=int(end.sum()),scope=int(scope.sum()),scope_suffix=int((scope&suffix).sum()),scope_terminal=int((scope&(v[:,-1]==tt[:,-1])).sum()),all_calls_correct=int((v==tt).all(1).sum()))
    v=pred['cycle'];u=pred[f'fixed-{n}'];cc=v[:,cut+n-1]==y[:,cut-1];ff=u[:,cut+n-1]==y[:,cut-1];cs=(v[:,cut+n:]==y[:,cut:]).all(1);fs=(u[:,cut+n:]==y[:,cut:]).all(1);scope=base&cc&ff
    row=dict(bank=bank,file=p.stem,tick=tick,stats=stats,both_end_scope=int(scope.sum()),both_suffix=int((scope&cs&fs).sum()),cycle_only=int((scope&cs&~fs).sum()),fixed_only=int((scope&~cs&fs).sum()),both_bad=int((scope&~cs&~fs).sum()),cycle_only_idx=np.flatnonzero(scope&cs&~fs).tolist(),fixed_only_idx=np.flatnonzero(scope&~cs&fs).tolist(),both_bad_idx=np.flatnonzero(scope&~cs&~fs).tolist());rows.append(row);raw.append(dict(bank=bank,file=p.stem,tick=tick,pred={k:v.tolist() for k,v in pred.items()}));print(bank,p.stem,tick,row['both_end_scope'],row['both_suffix'],row['cycle_only'],row['fixed_only'],row['both_bad'],flush=True)
 (P/'results.json').write_text(json.dumps(dict(wall_seconds=time.time()-t0,source_sha256={str(p.relative_to(S)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [S/'audit.py',S/'base_audit.py']+list((S/'trajectory/results/pointer').glob('*.pt'))},rows=rows),indent=2))
 with gzip.GzipFile(P/'traces.json.gz','wb',mtime=0) as f:f.write(json.dumps(dict(banks=banks,rows=raw),separators=(',',':')).encode())
if __name__=='__main__':main()
