from run import *

def getq(w,x,z,h,cut,L,mode):
 q=a.linear(w,x[:,:1],'enc');r=a.linear(w,x[:,1:],'enc');rr=a.linear(w,z[:,1:],'enc');ps=[]
 for t in range(cut+L):
  rows=rr if mode=='fixed' and t>=cut else r;q=a.block(w,q,np.concatenate((q,rows),1));ps.append(a.linear(w,a.norm(w,q[:,0],'final'),'out').argmax(-1))
 return q,r,np.stack(ps,1)
def suffix(w,q,r,h):
 out=[]
 for _ in range(h):q=a.block(w,q,np.concatenate((q,r),1));out.append(a.linear(w,a.norm(w,q[:,0],'final'),'out').argmax(-1))
 return np.stack(out,1)
def norm(q):return np.linalg.norm(q,axis=-1,keepdims=True)
def scale(q,r):return q*(norm(r)/norm(q))
def main():
 start=time.time();x,y=aa.bank(8,4,'long',N,6);z=fixed(x,y[:,0]);cut=1;n=8;tt=truth(x,z,4,cut,n,False);tc=truth(x,z,4,cut,n,True);records=[];raw=[]
 for p in sorted((S/'trajectory/results/pointer').glob('*.json')):
  ref=json.loads(p.read_text());wt=a.load_pt(p.with_suffix('.pt'))
  for tick in (0,600):
   if tick==0 and p.stem.endswith('-rl'):continue
   w=wt['t'+str(tick)];assert a.digest(w)==ref['hashes']['t'+str(tick)];pred={};seam={};magnitudes={};scopes=[]
   for ix in np.array_split(np.arange(N),4):
    b,r,bp=getq(w,x[ix],z[ix],4,cut,0,'base');c,_,cp=getq(w,x[ix],z[ix],4,cut,n,'cycle');f,_,fp=getq(w,x[ix],z[ix],4,cut,n,'fixed');cases={'base':b,'cycle':c,'fixed':f,'fixed_to_base':scale(f,b),'fixed_to_cycle':scale(f,c),'cycle_to_fixed':scale(c,f),'cycle_to_base':scale(c,b),'fixed_identity':scale(f,f)};qb=suffix(w,b,r,3);scope=(bp==y[ix,:cut]).all(1)&(qb==y[ix,cut:]).all(1)&(cp==tc[ix,:cut+n]).all(1)&(fp==tt[ix,:cut+n]).all(1);scopes.append(scope)
    assert np.array_equal(cases['fixed_identity'],f)
    for k,q in cases.items():pred.setdefault(k,[]).append(suffix(w,q,r,3));seam.setdefault(k,[]).append(a.linear(w,a.norm(w,q[:,0],'final'),'out').argmax(-1));magnitudes.setdefault(k,[]).append(norm(q)[:,0,0]);
   pred={k:np.concatenate(v) for k,v in pred.items()};seam={k:np.concatenate(v) for k,v in seam.items()};mag={k:np.concatenate(v) for k,v in magnitudes.items()};scope=np.concatenate(scopes);assert np.array_equal(pred['fixed'],pred['fixed_identity']);stats={k:dict(suffix=int((scope&(v==y[:,cut:]).all(1)).sum()),seam_wrong=int((scope&(seam[k]!=y[:,0])).sum()),mean_norm=float(mag[k][scope].mean()) if scope.any() else None) for k,v in pred.items()};records.append(dict(file=p.stem,tick=tick,scope=int(scope.sum()),cases=stats));raw.append(dict(file=p.stem,tick=tick,scope=np.flatnonzero(scope).tolist(),pred={k:v.tolist() for k,v in pred.items()},seam={k:v.tolist() for k,v in seam.items()},norm={k:v.tolist() for k,v in mag.items()}));print(p.stem,tick,int(scope.sum()),{k:v['suffix'] for k,v in stats.items()},flush=True)
 (P/'scale_control.json').write_text(json.dumps(dict(wall_seconds=time.time()-start,records=records),indent=2));
 with gzip.GzipFile(P/'scale_raw.json.gz','wb',mtime=0) as f:f.write(json.dumps(raw,separators=(',',':')).encode())
if __name__=='__main__':main()
