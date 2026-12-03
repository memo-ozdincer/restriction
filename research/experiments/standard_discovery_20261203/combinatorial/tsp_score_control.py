from tsplib_transfer import *
def entropy(z):
 p=softmax(z);return -np.sum(p*np.log(np.maximum(1e-30,p)),axis=-1)
def calc(w,s,c,d,m,u,mode):
 p=np.tile(s,(16,1));vv=[TSP.cost(d,p).tolist()]
 for q in u:
  feat=TSP.features(c,d,m,p);gain=feat[:,:,12]
  if mode=='entropy':
   target=entropy(feat@w);lo=np.zeros(16);hi=np.full(16,100.)
   for k in range(18):
    med=(lo+hi)/2;ent=entropy(gain*med[:,None]);mask=ent>target;lo=np.where(mask,med,lo);hi=np.where(mask,hi,med)
   logits=gain*((lo+hi)/2)[:,None]
  else:logits=feat@w
  ps=softmax(logits);a=np.minimum((q[:,None]>ps.cumsum(1)).sum(1),len(m)-1)
  for z,(i,j) in enumerate(m[a]):p[z,i+1:j+1]=p[z,i+1:j+1][::-1]
  vv.append(TSP.cost(d,p).tolist())
 return np.array(vv).T.tolist()
def main():
 raw=json.load(gzip.open(P/'tsplib_raw.json.gz','rt'));seed=44;src=ROOT/'exposure_cpu_launch/results/common-results';w=np.array(json.load(open(src/f'tsp-root-{seed}.json'))['weights'],'f');init=np.random.default_rng(seed).normal(0,.02,15).astype('f');init[12]=w[12];gain=np.zeros(15,'f');gain[12]=w[12];orig=w.copy();orig[12]=10;out=[]
 for r in raw['rows']:
  c,d,o=load(r['case']);n=len(c);m=moves(n);rng=np.random.default_rng(219204+n);rows=[]
  for z in r['starts']:
   s,warm=repair(d,rng.permutation(n),m);assert s.tolist()==z['start'];u=rng.random((16,16));params={'train':w,'gain_learned':gain,'init_gain_learned':init,'train_gain10':orig,'entropy':w};rr={}
   for mode,v in params.items():rr[mode]=calc(v,s,c,d,m,u,mode)
   assert rr['train']==z['policy']['train44']['cost']
   # exact original kick rng sequence consumed
   for k in range(16):rng.integers(len(m))
   rows.append(dict(start=z['start'],startcost=z['startcost'],traces=rr))
  print(r['case'],{k:(min(min(map(min,z['traces'][k])) for z in rows),np.mean([z['startcost']-min(map(min,z['traces'][k])) for z in rows])) for k in params},flush=True)
  if r['case']=='berlin52':print('draw6',{k:min(map(min,rows[6]['traces'][k])) for k in params},flush=True)
  out.append(dict(case=r['case'],rows=rows))
 with gzip.GzipFile(P/'tsp_control.json.gz','wb',mtime=0) as f:f.write(json.dumps(out,separators=(',',':')).encode())
if __name__=='__main__':main()
