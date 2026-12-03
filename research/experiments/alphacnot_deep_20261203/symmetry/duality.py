from run import *

def invert(x):
 r=state(x);t=[1<<i for i in range(N)]
 for c in range(N):
  k=next(i for i in range(c,N) if (r[i]>>c)&1);r[c],r[k]=r[k],r[c];t[c],t[k]=t[k],t[c]
  for j in range(N):
   if j!=c and ((r[j]>>c)&1):r[j]^=r[c];t[j]^=t[c]
 assert r==[1<<i for i in range(N)];return sum(v<<(N*i) for i,v in enumerate(t))
def transpose(x):return sum(((int(x)>>(N*i+j))&1)<<(N*j+i) for i in range(N) for j in range(N))
def trans(x,kind):return x if kind==0 else invert(x) if kind==1 else transpose(x) if kind==2 else transpose(invert(x))
def backdual(seq,kind):
 if kind in (1,2):seq=seq[::-1]
 if kind in (2,3):seq=[AI[(ACT[a][1],ACT[a][0])] for a in seq]
 return seq

def main():
 t=time.time();gold=[pack(np.load(b.R/f'Gold Matrices/Card_5/matrix_{i:03}.npy',allow_pickle=False)) for i in range(100)];coords=[(k,p) for k in range(4) for p in PERMS];roots=np.array([int(conj([trans(s,k)],p)[0]) for s in gold for k,p in coords],np.uint32);assert np.array_equal(D[roots],np.repeat(D[gold],len(coords)));out={};rng=np.random.default_rng(20261203);fixed={k:[rng.choice(len(coords),k,replace=False).tolist() for _ in range(32)] for k in (1,4,16,50)}
 for mode in ('mix','inf'):
  w,meta=b.read_checkpoint(b.R/f'trained_models/Card_5/identity-{mode}/alphacnot_5ALL_id.pkl',5);seq,status,calls=greedy(w['pi'],roots);rows=[]
  for j,s in enumerate(gold):
   ls=[]
   for i,(k,p) in enumerate(coords):
    ix=j*len(coords)+i;seq0=seq[ix];z=backdual(transback(seq0,p),k);solved=status[ix]=='solved'
    if solved:assert verify(s,z),(j,k,p,seq0,z)
    ls.append(dict(kind=k,perm=list(p),length=len(z) if solved else -1,status=status[ix],translated=z))
   rows.append(dict(gold=j,distance=int(D[s]),original=ls[0],orientations=ls))
  lengths=np.array([[r['length'] if r['length']>=0 else 100 for r in x['orientations']] for x in rows]);d=D[gold].astype(int);print(mode,'native',int((lengths[:,0]==d).sum()),'all120',int((lengths[:,:120].min(1)==d).sum()),'all480',int((lengths.min(1)==d).sum()),'21 best',lengths[21].min(),'23 best',lengths[23].min(),'calls',calls,flush=True)
  samples={str(k):dict(mean_opt=float(np.mean([np.sum(lengths[:,ix].min(1)==d) for ix in xs])),mean_gap=float(np.mean([np.mean(lengths[:,ix].min(1)-d) for ix in xs]))) for k,xs in fixed.items()}
  out[mode]=dict(meta=meta,network_unique_states=calls,actual_proposals=len(roots),mean_raw_length=float(lengths[:,0].mean()),fixed_orientation_sweep=samples,rows=rows)
 import gzip
 with gzip.GzipFile(P/'duality_raw.json.gz','wb',mtime=0) as f:f.write(json.dumps(dict(coords=[(k,list(p)) for k,p in coords],fixed=fixed,models=out),separators=(',',':')).encode())
 (P/'duality_summary.json').write_text(json.dumps(dict(wall_seconds=time.time()-t,models={m:{k:v for k,v in d.items() if k!='rows'} for m,d in out.items()}),indent=2))
if __name__=='__main__':main()
