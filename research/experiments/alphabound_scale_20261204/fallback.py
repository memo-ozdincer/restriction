import json,sys,subprocess,time
from pathlib import Path
import numpy as np
from scale import graph,decoder,greedy_pack,optimize_cycles,check_cert,HERE
def assignment_from_route(n,g,nodes,events):
  layout=list(range(n));i=0;t=-1;last=None;out=[0]*len(nodes)
  for s in events:
   if s!='gate':layout[s],layout[s+1]=layout[s+1],layout[s];continue
   a,b=g[i];assert abs(layout.index(a)-layout.index(b))==1;i+=1
   k=tuple(sorted((a,b)))
   if last==k:continue
   last=k;t+=1
   for j,c in enumerate(q for q in range(n) if q not in (a,b)):
    v=1+t*(n-2)+j;assert nodes[v]==(t,c)
    out[v]=int(layout.index(a)>layout.index(c))
  assert i==len(g)
  return out
def run(name,row,baseline):
  n=row['n'];g=row['interactions'];nodes,edges=graph(n,g);t=time.perf_counter()
  route=min([*baseline['ordered_sabre'],*([] if 'h4' not in baseline else [baseline['h4']])],key=lambda x:x['cost'])
  x=assignment_from_route(n,g,nodes,route['events'])
  initial=int(sum((x[u]^x[v])!=s for u,v,s,*_ in edges))
  data=f'{len(nodes)} {len(edges)} 10\n'+' '.join(map(str,x))+'\n'+'\n'.join(f'{a} {b} {s}' for a,b,s,*_ in edges)+'\n'
  p=subprocess.run([str(HERE/'improve')],input=data,text=True,capture_output=True,check=True)
  x=list(map(int,p.stdout.split()));assert len(x)==len(nodes)
  cost=int(sum((x[u]^x[v])!=s for u,v,s,*_ in edges));assert cost<=initial
  physical,events=decoder(n,g,nodes,x)
  print(name,'baseline',route['cost'],'abstract',initial,'→',cost,'decoded',physical,p.stderr,flush=True)
  start=time.perf_counter()
  first,err=greedy_pack(nodes,edges,x,HERE/'cycle_pack',10)
  lb,_=check_cert(len(nodes),edges,[(c,1) for c in first],1)
  best,den,log,_=optimize_cycles(nodes,edges,x,first,max(1,60-int(time.perf_counter()-start)),HERE/'cycle_pack')
  lower,num=check_cert(len(nodes),edges,best,den)
  if lower<lb:best=[(c,1) for c in first];den=1;lower,num=check_cert(len(nodes),edges,best,den)
  assert lower<=cost<=physical
  out=dict(name=name,baseline_upper=route['cost'],initial_abstract=initial,abstract=cost,decoded=physical,lower=lower,certificate=best,den=den,numerator=num,cert_log=log,assignment=x,events=events,total_seconds=time.perf_counter()-t)
  print('RESULT',name,lower,cost,physical,out['total_seconds'],flush=True)
  Path('fallback_out').mkdir(exist_ok=True);Path('fallback_out',name+'.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
if __name__=='__main__':
 name=sys.argv[1];row=next(r for r in json.load(open(HERE/'inputs.json')) if r['name']==name)
 run(name,row,json.load(open(HERE/'baseline_out'/(name+'.json'))))
