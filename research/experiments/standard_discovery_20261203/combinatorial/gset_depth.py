from gset_audit import *
from gset_control import setup,scalar
def main():
 start=time.time();out=[];checks=json.load(gzip.open(P/'gset_raw.json.gz','rt'));ctl=json.load(gzip.open(P/'gset_control.json.gz','rt'));top=ctl['selected'];N=512
 for i in (1,14,35,43,55):
  A,e=read(i);n=A.shape[0];rng=np.random.default_rng(410287+i);x=rng.standard_normal((4,n),dtype='f');degree=np.asarray(A.sum(1)).ravel();obs=np.stack([x,np.broadcast_to(degree/3,(4,n))],-1);M=setup(A);r=[]
  for seed in range(42,46):
   p=SRC/'results'/f'cut-{seed}-fixed.json';w={k:np.array(v,dtype='f') for k,v in json.load(open(p))['weights'].items()};h=np.zeros((4,n,16),'f');bx=obs@w['obs']+w['bias'];vals=[];best=np.full(4,-1);bestcuts=[];opt1=0;opt2=0;escape=0;lasts=None
   bestcuts=[None]*4
   for t in range(N):
    near=(M@h.transpose(1,0,2).reshape(n,-1)).reshape(n,4,16).transpose(1,0,2);h=np.tanh(h@w['self']+near@w['near']+bx);s=np.where(h@w['out']+w['ob'][0]>0,1,-1);vs=[score(z,e) for z in s];vals.append(vs)
    gg=[gains(z,A,e) for z in s];o1=np.array([int(v[0].max())<=0 for v in gg]);o2=np.array([int(v[0].max())<=0 and int(v[1].max())<=0 for v in gg]);opt1+=int(o1.sum());opt2+=int(o2.sum());escape+=int(sum((np.array(vs)>np.array(vals[-2]))&lasts)) if lasts is not None else 0;lasts=o1
    for j,v in enumerate(vs):
     if v>best[j]:best[j]=v;bestcuts[j]=s[j].tolist()
   vals=np.array(vals);previous=next(a for a in checks['rows'] if a['graph']==i and a['seed']==seed);assert np.array_equal(vals[:48].T,np.array([a['values'] for a in previous['rows']]))
   r.append(dict(kind='neural',seed=seed,vals=vals.T.tolist(),best=best.tolist(),bestcuts=bestcuts,opt1=opt1,opt2=opt2,escapes=escape))
  for _,a,b,c in top:
   ss=scalar(M,x,a,b,c,N);vals=np.array([[score(q,e) for q in z] for z in ss]).T
   r.append(dict(kind='scalar',params=[a,b,c],vals=vals.tolist(),best=vals.max(1).tolist(),bestcuts=[ss[np.argmax(vals[j]),j].tolist() for j in range(4)]))
  for k in ('neural','scalar'):
   rr=[z for z in r if z['kind']==k];v=np.concatenate([np.array(z['vals']) for z in rr]);print(i,k,'avg',np.round(v[:,np.array([6,12,24,48,96,192,384,512])-1].mean(0),2),'best',v.max(),flush=True)
  out.append(dict(graph=i,rows=r))
 with gzip.GzipFile(P/'gset_depth.json.gz','wb',mtime=0) as f:f.write(json.dumps(dict(results=out,seconds=time.time()-start),separators=(',',':')).encode())
if __name__=='__main__':main()
