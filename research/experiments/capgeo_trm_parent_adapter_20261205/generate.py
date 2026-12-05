import json,random,subprocess,collections,hashlib,time,sys
from pathlib import Path
from data import valid,solve
p=Path(__file__).parent;mode=sys.argv[1];seed=604530 if mode=='train' else 604531;r=json.loads((p/(mode+'_roots.json')).read_text())['data']['public9'];rows=[];rejects=[];rng=random.Random(seed);st=time.monotonic()
def solve_batch(boards):
 s=str(len(boards))+'\n'+'\n'.join(' '.join(map(str,b)) for b in boards)+'\n'
 o=subprocess.run([str(p/'solver')],input=s,text=True,capture_output=True,check=True).stdout.splitlines();assert len(o)==len(boards)
 rr=[list(map(int,x.split())) for x in o];assert all(len(t)==83 for t in rr)
 return [(x[0],x[1],x[2:]) for x in rr]
def hist(b):return sorted(b.count(i) for i in range(1,10))
def global_relabel(old,new):
 mapping={};inverse={}
 for a,b in zip(old,new):
  if a in mapping and mapping[a]!=b:return False
  if b in inverse and inverse[b]!=a:return False
  mapping[a]=b;inverse[b]=a
 return True
originals=solve_batch(r['boards'])
for idx,(b,(n,calls,orig)) in enumerate(zip(r['boards'],originals)):
 assert n==1 and valid(orig,b,9,3,3)
 opts=[(j,v) for j,x in enumerate(b) if x for v in range(1,10) if v!=x];rng.shuffle(opts)
 candidates=[];meta=[]
 for j,v in opts:
  ed=b.copy();ed[j]=v
  if hist(ed)==hist(b):continue
  candidates.append(ed);meta.append((j,v))
 # one finite complete candidate solve; select first independently of neural results.
 out=solve_batch(candidates);chosen=None
 for (j,v),ed,(cnt,vcalls,new) in zip(meta,candidates,out):
  if cnt!=1:continue
  assert valid(new,ed,9,3,3)
  if global_relabel(orig,new):continue
  changed=[i for i,(x,y) in enumerate(zip(orig,new)) if x!=y];assert changed and j in changed
  k=rng.choice([i for i,x in enumerate(b) if not x]);ctrl=b.copy();ctrl[k]=orig[k]
  chosen=dict(index=idx,public_index=r['indices'][idx],original=b,edited=ed,control=ctrl,edit_index=j,old_digit=b[j],new_digit=v,n_clue_edits=1,n_solution_edits=len(changed),original_solution=orig,edited_solution=new,hist_old=hist(b),hist_new=hist(ed),candidate_count=len(candidates),solver_calls_original=calls,solver_calls_edited=vcalls,candidate_unique_count=sum(t[0]==1 for t in out),control_index=k)
  break
 if chosen:rows.append(chosen)
 else:rejects.append(dict(index=idx,public_index=r['indices'][idx],candidate_count=len(candidates),candidate_unique_count=sum(t[0]==1 for t in out)))
 if (idx+1)%16==0:print(idx+1,len(rows),len(rejects),time.monotonic()-st,flush=True)
# Independently reproduce exact uniqueness for every selected old+edited pair in Python original solver.
for row in rows:
 for side in ('original','edited'):
  sols,n=solve(row[side],9,3,3,cap=2);assert len(sols)==1 and sols[0]==row[side+'_solution'],row['public_index']
out=dict(seed=seed,origin='official train.csv roots; generated one-clue nonisomorphic mutations; separate train/validation partitions',rows=rows,rejected=rejects,elapsed=time.monotonic()-st)
(p/(mode+'_pairs.json')).write_text(json.dumps(out,separators=(',',':'))+'\n')
print('selected',len(rows),'rejected',len(rejects),'wall',time.monotonic()-st,flush=True)
