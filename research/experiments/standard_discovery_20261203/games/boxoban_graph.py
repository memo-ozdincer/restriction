from boxoban import *

def build(b,cap=200000):
 i,f,g,b0,p0,_=b;start=(b0,min(reach(f,b0,p0,10)));ids={start:0};states=[start];edges=[];acts=[]
 for bb,p in states:
  ac=[] if bb==g else actions(f,bb,p,10);row=[]
  for a in ac:
   bn,pn=apply(bb,a);key=(bn,min(reach(f,bn,pn,10)))
   if key not in ids:
    if len(states)>=cap:return None
    ids[key]=len(states);states.append(key)
   row.append(ids[key])
  edges.append(row);acts.append(ac)
 K=16;ns=np.zeros((len(states),K),int);ok=np.zeros_like(ns,bool);goal=np.array([u==g for u,v in states]);assert goal.any()
 for k,row in enumerate(edges):
  if not row:ns[k,0]=k;ok[k,0]=1
  else:ns[k,:len(row)]=row;ok[k,:len(row)]=1
 rev=[[] for _ in states]
 for k,row in enumerate(edges):
  for j in row:rev[j].append(k)
 d=np.full(len(states),-1,int);q=list(np.flatnonzero(goal));d[q]=0
 for j in q:
  for k in rev[j]:
   if d[k]<0:d[k]=d[j]+1;q.append(k)
 return states,ns,ok,goal,d,acts

def probs(w,board,st):
 return np.concatenate([forward(w,*inputs([board]*len(a),a,10)[:4],10,6) for a in [st[i:i+512] for i in range(0,len(st),512)]])
def mirror(b):
 i,f,g,bb,p,s=b;F=lambda x:x//10*10+9-x%10;return i,set(map(F,f)),tuple(sorted(map(F,g))),tuple(sorted(map(F,bb))),F(p),s

def evalp(p,ns,ok,goal,d,scope):
 p=p.astype(float);p/=p.sum(1,keepdims=True);vv=np.zeros(len(p));vv[goal]=1
 for t in range(1,81):vv=(p*vv[ns]).sum(1);vv[goal]=1
 shortest=ok&(d[ns]==d[:,None]-1)&(d[ns]>=0);feas=ok&(d[ns]>=0)
 return dict(root=float(vv[0]),scopes={k:dict(n=int(s.sum()),success=float(vv[s].mean()) if s.any() else None,optimal=float((p*shortest).sum(1)[s].mean()) if s.any() else None,viable=float((p*feas).sum(1)[s].mean()) if s.any() else None) for k,s in scope.items()})
def main():
 t=time.time();B=[b for b in parse() if b[0] in (607,959)];out={};raw={}
 for b in B:
  i,f,g,bb,pp,_=b;_,rd=htables(f,g,10);v=build(b)
  if v is None:out[i]={'complete':False};continue
  st,ns,ok,go,d,acts=v;h=np.array([heuristic(u,rd) for u,_ in st]);valid=d>0;shortest=ok&(d[ns]==d[:,None]-1)&(d[ns]>=0);viable=ok&(d[ns]>=0);pr0={};scores=h.copy();first=None
  for k in range(1,7):
   vals=np.where(ok,scores[ns],100000);mask=(vals==vals.min(1,keepdims=True))&ok;p=mask/mask.sum(1,keepdims=True);pr0[f'look{k}']=p
   if k==1:first=mask.copy()
   scores=vals.min(1);scores[go]=0
  m0=pr0['look1'];uniform=ok/ok.sum(1,keepdims=True)
  for e in (.05,.1,.2,.4,.8):pr0[f'eps{e}']=(1-e)*m0+e*uniform
  scope=dict(feasible=valid,all_min_dead=valid&~(first&viable).any(1),all_min_nonoptimal=valid&~(first&shortest).any(1),uphill_necessary=valid&~(viable&(h[ns]<=h[:,None])).any(1))
  out[i]=dict(complete=True,n=len(st),root_distance=int(d[0]),goal_states=int(go.sum()),feasible=int((d>=0).sum()),scopes={k:int(v.sum()) for k,v in scope.items()},results={},mirror={})
  for k,p in pr0.items():out[i]['results'][k]=evalp(p,ns,ok,go,d,scope)
  # A* shortest path independent verify, count exact lower-bound worsens from raw actions.
  a=astar(b,rd,20000);states=[];cur=bb;pl=pp;up=[]
  for m in a['walk']:
   pre=heuristic(cur,rd);q=pl+m;push=q in cur;cur,pl=replay(f,cur,pl,[m],10)
   if push:states.append([list(cur),pl]);up.append([pre,heuristic(cur,rd)])
  assert cur==g and len(up)==d[0];out[i]['optimal_bound_path']=up
  bm=mirror(b);F=lambda x:x//10*10+9-x%10;mst=[(tuple(sorted(map(F,u))),F(p)) for u,p in st];norm_orders=np.zeros((len(st),16),int)
  for k,(a,(box,pos)) in enumerate(zip(acts,mst)):
   a2=[] if box==bm[2] else actions(bm[1],box,pos,10);assert len(a)==len(a2)
   for j,ac in enumerate(a):norm_orders[k,j]=next(l for l,ac2 in enumerate(a2) if ac2[:3]==tuple(map(F,ac[:3])))
  for fp in sorted(MODELS.glob('*.json')):
   if not fp.name.startswith(('fixed','noise','logit')):continue
   w=load(fp);p=probs(w,b,st);out[i]['results'][fp.stem]=evalp(p,ns,ok,go,d,scope);pm=probs(w,bm,mst);diff=np.abs(p-np.take_along_axis(pm,norm_orders,1));maxdiff=float(diff[ok].max());out[i]['mirror'][fp.stem]=maxdiff;assert maxdiff<1e-5,(i,fp.stem,maxdiff)
   print(i,fp.stem,out[i]['results'][fp.stem]['root'],flush=True)
   if fp.stem in ('fixed-43','noise-44'):
    ix=np.flatnonzero(scope['all_min_dead']&((p*viable).sum(1)>.9));ix=ix[np.argsort((p*viable).sum(1)[ix])[-3:]];raw[f'{i}-{fp.stem}']=[dict(box=st[j][0],player=st[j][1],distance=int(d[j]),h=int(h[j]),actions=[[ac[0],ac[1],int(h[ns[j,k]]),int(d[ns[j,k]]),float(p[j,k])] for k,ac in enumerate(acts[j])]) for j in ix]
  print('graph',i,len(st),out[i]['scopes'],flush=True)
 (P/'boxoban_graph.json').write_text(json.dumps(dict(seconds=time.time()-t,levels=out,raw=raw),indent=2))
if __name__=='__main__':main()
