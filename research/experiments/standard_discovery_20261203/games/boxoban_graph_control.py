from boxoban_graph import *

def main():
 t=time.time();out={}
 for b in [b for b in parse() if b[0] in (607,959)]:
  i,f,g,bb,pp,_=b;_,rd=htables(f,g,10);st,ns,ok,go,d,acts=build(b);h=np.array([heuristic(u,rd) for u,v in st]);valid=d>0;shortest=ok&(d[ns]==d[:,None]-1)&(d[ns]>=0);viable=ok&(d[ns]>=0);dead=np.array([not bool(ac) for ac in acts])&~go;pr0={};scores=h.copy();first=None
  for k in range(1,9):
   vals=np.where(ok,scores[ns],100000);mask=(vals==vals.min(1,keepdims=True))&ok;p=mask/mask.sum(1,keepdims=True);pr0[f'look{k}']=p
   if k==1:first=mask.copy()
   scores=vals.min(1);scores[go]=0;scores[dead]=100000
  m0=pr0['look1'];uniform=ok/ok.sum(1,keepdims=True)
  for k,p in list(pr0.items()):pr0[k+'-eps.1']=.9*p+.1*uniform
  for e in (.05,.2,.4,.8):pr0[f'eps{e}']=(1-e)*m0+e*uniform
  scope=dict(feasible=valid,all_min_dead=valid&~(first&viable).any(1),all_min_nonoptimal=valid&~(first&shortest).any(1),uphill_necessary=valid&~(viable&(h[ns]<=h[:,None])).any(1))
  out[i]={k:evalp(p,ns,ok,go,d,scope) for k,p in pr0.items()};print(i,{k:round(v['root'],4) for k,v in out[i].items()},flush=True)
 (P/'boxoban_graph_control.json').write_text(json.dumps(dict(seconds=time.time()-t,levels=out),indent=2))
if __name__=='__main__':main()
