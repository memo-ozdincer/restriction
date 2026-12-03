from gset_control import *
def main():
 A,e=read(55);n=A.shape[0];M=setup(A);x=np.random.default_rng(410342).standard_normal((4,n),dtype='f');ref=json.load(gzip.open(P/'gset_escape.json.gz','rt'));case=next(z for z in ref if z['pairgain']<=0 and z['next_higher_tick'] is not None);s=np.array(case['before']);target=score(s,e);g,p=gains(s,A,e);assert g.max()<=0 and p.max()<=0 and target==case['cost']
 # Exact independently enumerate all pairs, efficient derivation via gain for nonadjacent and actual pair replay for edges.
 for i in range(len(e)):
  u,v=e[i];z=s.copy();z[[u,v]]*=-1;assert score(z,e)-target==p[i]
 # Nonadjacent pair gain = sum of individually nonpositive gains. No need to enumerate them.
 controls=[];rng=np.random.default_rng(40291)
 for frac in (.01,.02,.05):
  for j in range(32):
   z=s.copy();idx=rng.choice(n,int(n*frac),replace=False);z[idx]*=-1;val,moves,last=repair(z,A,e);controls.append(dict(frac=frac,seed=j,first=score(z,e),result=val,repair_steps=len(moves),kicks=idx.tolist()))
 # neutral sequential move (still exact feasible cut) uniform draw, then strict descent
 for j in range(32):
  z=s.copy();moved=[]
  for _ in range(10):
   g,p=gains(z,A,e);legal=np.flatnonzero(g==0)
   if not len(legal):break
   i=int(rng.choice(legal));z[i]*=-1;moved.append(i)
  val,moves,last=repair(z,A,e);controls.append(dict(frac='neutral10',seed=j,first=score(z,e),result=val,repair_steps=len(moves),kicks=moved))
 top=json.load(gzip.open(P/'gset_control.json.gz','rt'))['selected'];scc=[]
 for _,a,b,c in top:
  tr=scalar(M,x,a,b,c,512);vals=np.array([[score(z,e) for z in row] for row in tr]);seen=set()
  for t,row in enumerate(tr):
   for j,z in enumerate(row):
    g,p=gains(z,A,e)
    if g.max()>0:continue
    key=(j,(z*z[0]).tobytes())
    if key in seen:continue
    seen.add(key);later=np.flatnonzero(vals[t+1:,j]>vals[t,j]);scc.append(dict(params=[a,b,c],draw=j,tick=t+1,score=int(vals[t,j]),pairgain=int(p.max()),later_tick=None if not len(later) else int(t+later[0]+2),later_score=None if not len(later) else int(vals[t+later[0]+1,j]),before=z.tolist()))
 print('target',target)
 for frac in (.01,.02,.05,'neutral10'):
  v=[z for z in controls if z['frac']==frac];print(frac,'wins',sum(z['result']>target for z in v),'best',max(z['result'] for z in v),'steps',np.mean([z['repair_steps'] for z in v]))
 print('scalar unique local opt',len(scc),'later',sum(z['later_tick'] is not None for z in scc),'pairopt',sum(z['pairgain']<=0 for z in scc),'pairopt later',sum(z['pairgain']<=0 and z['later_tick'] is not None for z in scc))
 with gzip.GzipFile(P/'gset_escape_control.json.gz','wb',mtime=0) as f:f.write(json.dumps(dict(controls=controls,scalar=scc),separators=(',',':')).encode())
if __name__=='__main__':main()
