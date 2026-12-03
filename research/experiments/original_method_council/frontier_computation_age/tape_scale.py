from scale_control import *
from tapes import A,B,inverse,oracle

def q_tape(w,x,z,h,cut,tape):
 q=a.linear(w,x[:,:1],'enc');r=a.linear(w,x[:,1:],'enc');rr=a.linear(w,z[:,1:],'enc');ps=[]
 for t in range(cut+len(tape)):
  rows=rr if cut<=t and tape[t-cut]=='-' else r;q=a.block(w,q,np.concatenate((q,rows),1));ps.append(a.linear(w,a.norm(w,q[:,0],'final'),'out').argmax(-1))
 return q,r,np.stack(ps,1)
def main():
 start=time.time();x,y=aa.bank(8,4,'long',N,6);z=inverse(x);cut=1;tt={k:oracle(x,z,4,cut,t) for k,t in [('A',A),('B',B)]};records=[];raw=[]
 for p in sorted((S/'trajectory/results/pointer').glob('*.json')):
  ref=json.loads(p.read_text());wt=a.load_pt(p.with_suffix('.pt'))
  for tick in (0,600):
   if tick==0 and p.stem.endswith('-rl'):continue
   w=wt['t'+str(tick)];assert a.digest(w)==ref['hashes']['t'+str(tick)];pred={};seam={};mags={};sc=[]
   for ix in np.array_split(np.arange(N),4):
    b,r,bp=q_tape(w,x[ix],z[ix],4,cut,'');qa,_,ap=q_tape(w,x[ix],z[ix],4,cut,A);qb,_,bp2=q_tape(w,x[ix],z[ix],4,cut,B);scope=(bp==y[ix,:cut]).all(1)&(suffix(w,b,r,3)==y[ix,cut:]).all(1)&(ap==tt['A'][ix,:17]).all(1)&(bp2==tt['B'][ix,:17]).all(1);sc.append(scope);cases={'A':qa,'B':qb,'A_to_base':scale(qa,b),'B_to_base':scale(qb,b),'A_to_B':scale(qa,qb),'B_to_A':scale(qb,qa)}
    for k,q in cases.items():pred.setdefault(k,[]).append(suffix(w,q,r,3));seam.setdefault(k,[]).append(a.linear(w,a.norm(w,q[:,0],'final'),'out').argmax(-1));mags.setdefault(k,[]).append(norm(q)[:,0,0]);
   pred={k:np.concatenate(v) for k,v in pred.items()};seam={k:np.concatenate(v) for k,v in seam.items()};mag={k:np.concatenate(v) for k,v in mags.items()};scope=np.concatenate(sc);stats={k:dict(suffix=int((scope&(v==y[:,cut:]).all(1)).sum()),seam_wrong=int((scope&(seam[k]!=y[:,0])).sum()),mean_norm=float(mag[k][scope].mean()) if scope.any() else None) for k,v in pred.items()};records.append(dict(file=p.stem,tick=tick,scope=int(scope.sum()),cases=stats));raw.append(dict(file=p.stem,tick=tick,scope=np.flatnonzero(scope).tolist(),pred={k:v.tolist() for k,v in pred.items()},seam={k:v.tolist() for k,v in seam.items()},norm={k:v.tolist() for k,v in mag.items()}));print(p.stem,tick,int(scope.sum()),{k:v['suffix'] for k,v in stats.items()},flush=True)
 (P/'tape_scale.json').write_text(json.dumps(dict(wall_seconds=time.time()-start,records=records),indent=2));
 with gzip.GzipFile(P/'tape_scale_raw.json.gz','wb',mtime=0) as f:f.write(json.dumps(raw,separators=(',',':')).encode())
if __name__=='__main__':main()
