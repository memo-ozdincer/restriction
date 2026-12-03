from run import *

def shorten(x,key,m):
 z=x.copy();f=table(x);keys=x[:,1:,:16].argmax(2);vals=x[:,1:,16:32].argmax(2)
 for i,k in enumerate(key):
  last=k
  for _ in range(m-1):last=f[i,last]
  u=int(np.flatnonzero(keys[i]==last)[0])+1;v=int(np.flatnonzero(vals[i]==k)[0])+1
  z[i,[u,v],16:32]=z[i,[v,u],16:32]
  q=k
  for _ in range(m):q=table(z[i:i+1])[0,q]
  assert q==k
 return z

def main():
 t0=time.time();out=[];raw=[];banks=[]
 for n,h,cut in [(8,4,1),(16,11,3)]:
  x,y=aa.bank(n,h,'long',N,6);key=y[:,cut-1];ms=[m for m in (1,2,4,8,16) if m<=n];zs={m:shorten(x,key,m) for m in ms};assert np.array_equal(zs[1],fixed(x,key)) and np.array_equal(zs[n],x)
  tt={m:truth(x,zs[m],h,cut,n,False) for m in ms};assert all(np.array_equal(v[:,cut+n:],y[:,cut:]) and np.array_equal(v[:,cut+n-1],key) for v in tt.values());bank=f'{n}-{h}-{cut}';banks.append(dict(bank=bank,truth={m:v.tolist() for m,v in tt.items()},base=y.tolist(),tables={m:table(z).tolist() for m,z in zs.items()}))
  for p in sorted((S/'trajectory/results/pointer').glob('*.json')):
   ref=json.loads(p.read_text());wts=a.load_pt(p.with_suffix('.pt'))
   for tick in (0,600):
    w=wts['t'+str(tick)];assert a.digest(w)==ref['hashes']['t'+str(tick)];pb=np.concatenate([run(w,xx,xx,h,cut,0,False) for xx in np.array_split(x,4)]);base=(pb==y).all(1);pred={m:np.concatenate([run(w,x[ix],zs[m][ix],h,cut,n,False) for ix in np.array_split(np.arange(N),4)]) for m in ms};correct={m:v==tt[m] for m,v in pred.items()};same=base.copy();all_correct=base.copy()
    for m in ms:same&=correct[m][:,cut+n-1];all_correct&=correct[m][:,:cut+n].all(1)
    row=dict(bank=bank,file=p.stem,tick=tick,all_end_scope=int(same.sum()),all_delay_correct_scope=int(all_correct.sum()),per_m={m:dict(end=int(correct[m][:,cut+n-1].sum()),fixed_scope=int((base&correct[m][:,cut+n-1]).sum()),fixed_suffix=int((base&correct[m][:,cut+n-1]&correct[m][:,cut+n:].all(1)).sum()),all_end_suffix=int((same&correct[m][:,cut+n:].all(1)).sum()),all_delay_suffix=int((all_correct&correct[m][:,cut+n:].all(1)).sum())) for m in ms},all_scope_indices=np.flatnonzero(same).tolist(),all_delay_indices=np.flatnonzero(all_correct).tolist());out.append(row);raw.append(dict(bank=bank,file=p.stem,tick=tick,pred={m:v.tolist() for m,v in pred.items()}));print(bank,p.stem,tick,row['all_end_scope'],[row['per_m'][m]['all_end_suffix'] for m in ms],flush=True)
 (P/'cycles.json').write_text(json.dumps(dict(wall_seconds=time.time()-t0,rows=out),indent=2));
 with gzip.GzipFile(P/'cycle_traces.json.gz','wb',mtime=0) as f:f.write(json.dumps(dict(banks=banks,rows=raw),separators=(',',':')).encode())
if __name__=='__main__':main()
