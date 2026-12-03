from gset_audit import *
from gset_control import setup
def main():
 i=55;A,e=read(i);n=A.shape[0];rng=np.random.default_rng(410287+i);x=rng.standard_normal((4,n),dtype='f');degree=np.asarray(A.sum(1)).ravel();obs=np.stack([x,np.broadcast_to(degree/3,(4,n))],-1);M=setup(A);out=[]
 for seed in (42,44,45):
  p=SRC/'results'/f'cut-{seed}-fixed.json';w={k:np.array(v,'f') for k,v in json.load(open(p))['weights'].items()};h=np.zeros((4,n,16),'f');bx=obs@w['obs']+w['bias'];vals=[];states=[];opts=[]
  for _ in range(512):
   near=(M@h.transpose(1,0,2).reshape(n,-1)).reshape(n,4,16).transpose(1,0,2);h=np.tanh(h@w['self']+near@w['near']+bx);s=np.where(h@w['out']+w['ob'][0]>0,1,-1);vals.append([score(z,e) for z in s]);states.append(s);gg=[gains(z,A,e) for z in s];opts.append([int(p.max()) if g.max()<=0 else 999 for g,p in gg])
  vals=np.array(vals);states=np.array(states);seen=set()
  for t,j in zip(*np.where(np.array(opts)!=999)):
   v=states[t,j];key=(j,(v*v[0]).tobytes())
   if key in seen:continue
   seen.add(key);future=np.flatnonzero(vals[t+1:,j]>vals[t,j]);end=int(t+1+future[0]) if len(future) else None
   if end is not None:
    path=vals[t:end+1,j];row=dict(seed=seed,draw=int(j),tick=int(t+1),cost=int(vals[t,j]),pairgain=int(opts[t][j]),next_higher_tick=end+1,path=path.tolist(),before=v.tolist(),after=states[end,j].tolist())
   else:row=dict(seed=seed,draw=int(j),tick=int(t+1),cost=int(vals[t,j]),pairgain=int(opts[t][j]),next_higher_tick=None,max_future=int(vals[t:,j].max()),before=v.tolist())
   out.append(row)
 print('unique',len(out),'later improvements',sum(z['next_higher_tick'] is not None for z in out),'2flip',sum(z['pairgain']<=0 for z in out),'2flip later improve',sum(z['pairgain']<=0 and z['next_higher_tick'] is not None for z in out))
 for z in out:
  if z['pairgain']<=0 or z['next_higher_tick'] is not None: print({k:v for k,v in z.items() if k not in ('before','after')})
 with gzip.GzipFile(P/'gset_escape.json.gz','wb',mtime=0) as f:f.write(json.dumps(out,separators=(',',':')).encode())
if __name__=='__main__':main()
