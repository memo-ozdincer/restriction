from pathlib import Path
import sys,time,json,hashlib,gzip,itertools
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'checkpoint_handoffs'))
import blocks as b
r=b.r;aa=r.aa;a=r.a
N=64
F=r.SOURCE/'source_weights/results/42-rl-soft01.pt'
def main():
 start=time.monotonic();w=a.load_pt(F);ref=json.loads((r.SOURCE/'results/frozen'/F.with_suffix('.json').name).read_text());assert a.digest(w)==ref['weights_hash'];bs=[b.block(w,i) for i in range(4)];out=[];raw=[]
 for bank,n,h,kind,cuts in r.BANKS:
  x,y=aa.bank(n,h,kind,r.N,4);x=x[:N];y=y[:N];nat=tuple(i%4 for i in range(h));sch=[nat];groups=['native'];one=[]
  for j in range(h):
   for k in range(4):
    if k==nat[j]:continue
    q=list(nat);q[j]=k;one.append(tuple(q))
  sch+=one;groups+=['one']*len(one);two=[]
  for j,k in itertools.combinations(range(h),2):
   for v in range(4):
    if v==nat[j]:continue
    for u in range(4):
     if u==nat[k]:continue
     q=list(nat);q[j]=v;q[k]=u;two.append(tuple(q))
  sch+=two;groups+=['two']*len(two);sch+=[(i,)*h for i in range(4)];groups+=['homogeneous']*4
  rand=np.random.default_rng(9191);sch += [tuple(map(int,row)) for row in rand.integers(0,4,size=(len(two),h))];groups+=['random']*len(two)
  q0=a.linear(w,x[:,:1],'enc');rows=a.linear(w,x[:,1:],'enc')
  # Depth-first trie computes common prefixes once; preserve batch size 64 and same model.
  pred=np.full((len(sch),len(x),h),-1,dtype=np.int16)
  def dfs(ix,q,t):
   if t>=h:return
   for z in range(4):
    sub=[i for i in ix if sch[i][t]==z]
    if not sub:continue
    nxt=r.step(bs[z],q,rows);p=r.decode(w,nxt);pred[sub,:,t]=p
    dfs(sub,nxt,t+1)
  dfs(list(range(len(sch))),q0,0);assert np.all(pred>=0);assert np.array_equal(pred[0],aa.forward(w,x,h,'rotate0').argmax(-1))
  f=pred[:,:,-1]==y[:,-1];p=(pred==y).all(2);g=np.array(groups);stat={}
  for kk in ('native','one','two','homogeneous','random'):
   test=g==kk;stat[kk]=dict(n=int(test.sum()),final_union=int(f[test].any(0).sum()),allpath_union=int(p[test].any(0).sum()),best_final=int(f[test].sum(1).max()),best_path=int(p[test].sum(1).max()))
  impossible=~f[0]&~f[g=='one'].any(0)&~f[g=='homogeneous'].any(0);rescue=impossible&p[g=='two'].any(0)
  examples=[]
  for i in np.flatnonzero(rescue):
   j=np.flatnonzero((g=='two')&p[:,i])[0];changed=[t for t,(aa_,bb_) in enumerate(zip(nat,sch[j])) if aa_!=bb_];constituents=[]
   for t in changed:
    xsch=list(nat);xsch[t]=sch[j][t];ind=sch.index(tuple(xsch));constituents.append(pred[ind,i].tolist())
   examples.append(dict(i=int(i),input=x[i].tolist(),truth=y[i].tolist(),nat=pred[0,i].tolist(),schedule=sch[j],two=pred[j,i].tolist(),constituent=constituents,random_rescue=bool(f[g=='random',i].any())))
  out.append(dict(bank=bank,statistics=stat,two_only_fullpath=int(rescue.sum()),two_only_final=int((impossible&f[g=='two'].any(0)).sum()),examples=examples));raw.append(dict(bank=bank,truth=y.tolist(),schedule=sch,group=groups,pred=pred.tolist())); print(bank,stat,'two_only',int(rescue.sum()),'secs',time.monotonic()-start,flush=True)
 (HERE/'latent_results.json').write_text(json.dumps(dict(checkpoint_sha=hashlib.sha256(F.read_bytes()).hexdigest(),elapsed=time.monotonic()-start,banks=out),indent=2));
 with gzip.GzipFile(HERE/'latent_raw.json.gz','wb',mtime=0) as fp:fp.write(json.dumps(raw,separators=(',',':')).encode())
if __name__=='__main__':main()
