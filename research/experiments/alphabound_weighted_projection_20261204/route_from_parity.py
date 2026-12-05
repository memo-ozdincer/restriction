import itertools as it,json
from pathlib import Path
from run import OLD
out=[]
for r in json.load(open(OLD/'scale.json'))['circuits']:
 name=r['name'];n=int(name.split('n')[-1]);g=r['interactions']
 d=json.load(open(name+'-temporal.json'));w=next(x for x in json.load(open('parity_witness.json')) if x['name']==name)
 nodes={tuple(pair):idx for idx,pair in enumerate(d['nodes'])}
 layout=list(range(n));moves=[];total=0
 for t,((a,b),group) in enumerate(it.groupby(g,key=lambda x:tuple(sorted(x)))):
  left=[u for u in layout if u not in (a,b) and w['assignment'][nodes[t,u]]==1]
  right=[u for u in layout if u not in (a,b) and w['assignment'][nodes[t,u]]==0]
  target=left+[u for u in layout if u in (a,b)]+right
  # insertion-sort realizes Kendall distance
  for i,u in enumerate(target):
   j=layout.index(u)
   while j>i:
    layout[j-1],layout[j]=layout[j],layout[j-1];moves.append(j-1);total+=1;j-=1
  assert abs(layout.index(a)-layout.index(b))==1
  for _ in group:moves.append('gate')
 # independent route check
 layout=list(range(n));i=0
 for m in moves:
  if m=='gate':
   a,b=g[i];assert abs(layout.index(a)-layout.index(b))==1;i+=1
  else:layout[m],layout[m+1]=layout[m+1],layout[m]
 assert i==len(g)
 print(name,'LB',w['cost'],'new feasible upper',total,'previous',r['route']['cost'],flush=True)
 out.append(dict(name=name,lower=w['cost'],cost=total,old_upper=r['route']['cost'],events=moves))
Path('parity_route.json').write_text(json.dumps(out,indent=1)+'\n')
