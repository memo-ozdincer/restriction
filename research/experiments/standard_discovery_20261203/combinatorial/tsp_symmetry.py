from tsplib_transfer import *
def main():
 raw=json.load(gzip.open(P/'tsplib_raw.json.gz','rt'));seed=44;w=np.array(json.load(open(ROOT/'exposure_cpu_launch/results/common-results/tsp-root-44.json'))['weights'],'f');init=np.random.default_rng(seed).normal(0,.02,15).astype('f');init[12]+=10;gain=np.zeros(15,'f');gain[12]=10;out=[]
 for r in raw['rows']:
  c,d,o=load(r['case']);n=len(c);m=moves(n);rng=np.random.default_rng(219204+n);rows=[]
  for z in r['starts']:
   s,_=repair(d,rng.permutation(n),m);assert s.tolist()==z['start'];u=rng.random((16,16));flx=c.copy();flx[:,0]=1-flx[:,0];fly=c.copy();fly[:,1]=1-fly[:,1];cases={'orig':(c,s),'xreflect':(flx,s),'yreflect':(fly,s),'xytranspose':(c[:,::-1].copy(),s),'reverse':(c,s[::-1].copy()),'rotate':(c,np.roll(s,n//3))};rec={}
   for k,(cc,ss) in cases.items():
    rec[k]={}
    for name,ww in [('trained',w),('init',init),('gain',gain)]:
     v,a=run(ww,ss,cc,d,m,u);rec[k][name]=dict(best=min(map(min,v)),trace=v,actions=a)
   assert rec['orig']['trained']['trace']==z['policy']['train44']['cost']
   for k in range(16):rng.integers(len(m))
   rows.append(dict(draw=z['draw'],root=z['startcost'],variants=rec))
  for k in cases:
   print(r['case'],k,{name:round(np.mean([z['root']-z['variants'][k][name]['best'] for z in rows]),2) for name in ('trained','init','gain')},flush=True)
  out.append(dict(case=r['case'],rows=rows))
 with gzip.GzipFile(P/'tsp_symmetry.json.gz','wb',mtime=0) as f:f.write(json.dumps(out,separators=(',',':')).encode())
if __name__=='__main__':main()
