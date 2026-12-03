from run import *
from collections import Counter
A='++----++++----++';B='++++--++------++'
assert len(A)==len(B)==16 and Counter(A)==Counter(B) and Counter(A[i:i+3] for i in range(14))==Counter(B[i:i+3] for i in range(14)) and A[:2]==B[:2] and A[-2:]==B[-2:]

def inverse(x):
 z=x.copy();f=table(x);keys=x[:,1:,:16].argmax(2)
 for i,k in enumerate(keys):
  inv=np.full(16,-1,int);inv[f[i,k]]=k;z[i,1:,16:32]=0;z[i,np.arange(len(k))+1,16+inv[k]]=1
 return z

def run_tape(w,x,z,h,cut,tape):
 q=a.linear(w,x[:,:1],'enc');r=a.linear(w,x[:,1:],'enc');rr=a.linear(w,z[:,1:],'enc');out=[]
 for t in range(h+len(tape)):
  rows=rr if cut<=t<cut+len(tape) and tape[t-cut]=='-' else r;q=a.block(w,q,np.concatenate((q,rows),1));out.append(a.linear(w,a.norm(w,q[:,0],'final'),'out').argmax(-1))
 return np.stack(out,1)
def oracle(x,z,h,cut,tape):
 f,g=table(x),table(z);q=x[:,0,:16].argmax(1);out=[]
 for t in range(h+len(tape)):q=(g if cut<=t<cut+len(tape) and tape[t-cut]=='-' else f)[np.arange(len(x)),q];out.append(q.copy())
 return np.stack(out,1)
def main():
 t0=time.time();out=[];raw=[];banks=[]
 for n,h,cut in [(8,4,1),(16,11,3)]:
  x,y=aa.bank(n,h,'long',N,6);z=inverse(x);tapes={'A':A,'B':B};tt={k:oracle(x,z,h,cut,t) for k,t in tapes.items()};assert all(np.array_equal(v[:,cut+16:],y[:,cut:]) and np.array_equal(v[:,cut+15],y[:,cut-1]) for v in tt.values());assert all(len(set(v[cut-1:cut+16]))==m for k,m in [('A',5),('B',7)] for v in tt[k]);bank=f'{n}-{h}-{cut}';banks.append(dict(bank=bank,truth={k:v.tolist() for k,v in tt.items()},base=y.tolist(),functions=table(x).tolist()))
  for p in sorted((S/'trajectory/results/pointer').glob('*.json')):
   ref=json.loads(p.read_text());wt=a.load_pt(p.with_suffix('.pt'))
   for tick in (0,600):
    w=wt['t'+str(tick)];assert a.digest(w)==ref['hashes']['t'+str(tick)];pb=np.concatenate([run_tape(w,xx,xx,h,cut,'') for xx in np.array_split(x,4)]);base=(pb==y).all(1);pr={k:np.concatenate([run_tape(w,x[ix],z[ix],h,cut,t) for ix in np.array_split(np.arange(N),4)]) for k,t in tapes.items()};ca=pr['A']==tt['A'];cb=pr['B']==tt['B'];end=base&ca[:,cut+15]&cb[:,cut+15];whole=base&ca[:,:cut+16].all(1)&cb[:,:cut+16].all(1);aok=ca[:,cut+16:].all(1);bok=cb[:,cut+16:].all(1);row=dict(bank=bank,file=p.stem,tick=tick,both_end_scope=int(end.sum()),both_delay_scope=int(whole.sum()),A_end_suffix=int((end&aok).sum()),B_end_suffix=int((end&bok).sum()),A_delay_suffix=int((whole&aok).sum()),B_delay_suffix=int((whole&bok).sum()),A_end=int(ca[:,cut+15].sum()),B_end=int(cb[:,cut+15].sum()),A_only_end=np.flatnonzero(end&aok&~bok).tolist(),B_only_end=np.flatnonzero(end&bok&~aok).tolist(),A_only_delay=np.flatnonzero(whole&aok&~bok).tolist(),B_only_delay=np.flatnonzero(whole&bok&~aok).tolist());out.append(row);raw.append(dict(bank=bank,file=p.stem,tick=tick,pred={k:v.tolist() for k,v in pr.items()}));print(bank,p.stem,tick,row['both_end_scope'],row['A_end_suffix'],row['B_end_suffix'],row['both_delay_scope'],row['A_delay_suffix'],row['B_delay_suffix'],flush=True)
 (P/'tapes.json').write_text(json.dumps(dict(tapes={'A':A,'B':B},wall_seconds=time.time()-t0,rows=out),indent=2));
 with gzip.GzipFile(P/'tape_traces.json.gz','wb',mtime=0) as f:f.write(json.dumps(dict(banks=banks,rows=raw),separators=(',',':')).encode())
if __name__=='__main__':main()
