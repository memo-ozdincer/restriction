from boxoban_graph import *

def main():
 t=time.time();b=next(x for x in parse() if x[0]==959);i,f,g,bb,pp,_=b;_,rd=htables(f,g,10);st,ns,ok,go,d,acts=build(b);h=np.array([heuristic(u,rd) for u,v in st]);dead=np.array([not bool(ac) for ac in acts])&~go;scores=h.copy();ranks={}
 for k in range(1,9):
  vals=np.where(ok,scores[ns],1000000)
  if k in (1,4,8):ranks[str(k)]=vals.copy()
  scores=vals.min(1);scores[go]=0;scores[dead]=100000
 out={};rng=np.random.default_rng(49012);tie_seeds=rng.random((2,*ok.shape));scope={'feasible':d>0}
 for typ in ('fixed-43','noise-44'):
  w=load(MODELS/(typ+'.json'));p=probs(w,b,st);qsort=np.sort(p,axis=1)[:,::-1];out[typ]={'native':evalp(p,ns,ok,go,d,scope)}
  for k,score in ranks.items():
   # integer heuristic values, perturb ties by strict subunit random key.
   qlist=[]
   for j,key in enumerate(tie_seeds):
    order=np.argsort(np.where(ok,score+key,1e9),axis=1);q=np.zeros_like(p);np.put_along_axis(q,order,qsort,axis=1);assert np.allclose(np.sort(q,axis=1)[:,::-1],qsort)
    out[typ][f'look{k}-rank-{j}']=evalp(q,ns,ok,go,d,scope);qlist.append(q)
   out[typ][f'look{k}-rank-mixture']=evalp((qlist[0]+qlist[1])/2,ns,ok,go,d,scope)
  for j,key in enumerate(tie_seeds):
   order=np.argsort(np.where(ok,key,1e9),axis=1);q=np.zeros_like(p);np.put_along_axis(q,order,qsort,axis=1);out[typ][f'random-rank-{j}']=evalp(q,ns,ok,go,d,scope)
  print(typ,{k:round(v['root'],5) for k,v in out[typ].items()},flush=True)
 (P/'boxoban_rank_control.json').write_text(json.dumps(dict(seconds=time.time()-t,results=out),indent=2))
if __name__=='__main__':main()
