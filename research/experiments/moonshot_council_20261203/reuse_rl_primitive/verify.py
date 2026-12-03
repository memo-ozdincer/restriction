import json,math,torch,numpy as np
from pathlib import Path
import run as r
old=r.r;HERE=Path(__file__).resolve().parent
torch.set_num_threads(1);torch.set_num_interop_threads(1)
def oracle(f,p):
 out=np.empty_like(f)
 for i,ff in enumerate(f):
  for j in range(len(ff)):
   a=j
   for _ in range(p):a=int(ff[a])
   out[i,j]=a
 return out
def cycle_oracle(f,p):
 out=[]
 for ff in f:
  n=len(ff);o=np.empty_like(ff);seen=np.zeros(n,bool)
  for i in range(n):
   if seen[i]:continue
   c=[];j=i
   while not seen[j]:seen[j]=1;c.append(j);j=int(ff[j])
   assert j==i
   for k,j in enumerate(c):o[j]=c[(k+p)%len(c)]
  out.append(o)
 return np.asarray(out)
def check(y,f,p):
 assert np.array_equal(y,cycle_oracle(f,p))
 return y.size
def stage(folder,num,n,report):
 m=old.Model('static-key');m.load_state_dict(torch.load(folder/f'stage{num}.pt',weights_only=True)['model']);m.eval();assert old.sh(m)==report['model_sha']
 z=np.load(folder/f'stage{num}_eval.npz');total=0
 for k,v in report['native'].items():
  if k=='cf':
   ids,f,g,y,yy,a,b=[z['cf_'+x] for x in ('ids','f','g','y','yy','a','b')];total+=check(y,f,2)+check(yy,g,2)
   assert np.array_equal(a,old.pred(m,ids,f,2,torch.device('cpu'))) and np.array_equal(b,old.pred(m,ids,g,2,torch.device('cpu')))
   assert ((a==y).all(1)&(b==yy).all(1)).sum()==v['both']
  else:
   ids,f,y,a=[z[k+'_'+q] for q in ('ids','f','y','pred')];p=int(k.split('-')[1]);total+=check(y,f,p);assert np.array_equal(a,old.pred(m,ids,f,p,torch.device('cpu')));assert (a==y).all(1).sum()==v['whole']
 return total
def check_trace(trace,f):
 c=f.copy();N=0;sc=[]
 for t,a in enumerate(trace.transpose(1,0,2)):
  assert np.array_equal(c,cycle_oracle(f,2**t));g=a==c;sc.append((int(g.all(1).sum()),int(g.sum())));N+=c.size;c=np.take_along_axis(c,c,axis=1)
 return N,sc
out={}
for folder in sorted(HERE.glob('*-*')):
 if not folder.is_dir() or folder.name=='p2-only-42' or not (folder/'report.json').exists():continue
 j=json.loads((folder/'report.json').read_text());N=0
 for i,s in enumerate(j['stages'],1):N+=stage(folder,i,[4,6,8][i-1],s)
 sc=0
 if (folder/'scale.json').exists():
  z=np.load(folder/'scale.npz');res=json.loads((folder/'scale.json').read_text());recovered={}
  for mode,rr in res.items():
   for k,v in rr['banks'].items():
    n,p=map(int,k.split('-')[:2]);kind=k.split('-')[2]
    if kind=='cf':
     if k+'_f'in z.files:f,g,y,yy=[z[k+'_'+a] for a in ('f','g','y','yy')]
     else:
      ids,f,g,y,yy=old.cfb(n,p,128,652100+100*n+p)
      for a,vv in [('ids',ids),('f',f),('g',g),('y',y),('yy',yy)]:recovered[k+'_'+a]=vv
     a,b=[z[mode+'_'+k+'_'+a] for a in ('a','b')];sc+=check(y,f,p)+check(yy,g,p);nn,s=check_trace(a,f);sc+=nn;nn,s=check_trace(b,g);sc+=nn;assert ((a[:,-1]==y).all(1)&(b[:,-1]==yy).all(1)).sum()==v['both']
    else:
     if k+'_f'in z.files:f,y=[z[k+'_'+a] for a in ('f','y')]
     else:
      ids,f,y=old.bank(n,p,kind,128,651100+100*n+p+1000*(kind=='random'))
      for a,vv in [('ids',ids),('f',f),('y',y)]:recovered[k+'_'+a]=vv
     a=z[mode+'_'+k+'_trace'];nn,s=check_trace(a,f);sc+=nn+check(y,f,p);assert s[-1]==(v['whole'],v['nodes'])
   if recovered:np.savez_compressed(folder/'scale_inputs_reconstructed.npz',**recovered)
 out[folder.name]=dict(stage_labels=N,scale_labels=sc)
# p2-only raw outputs and same source repeat.
folder=HERE/'p2-only-42';j=json.loads((folder/'report.json').read_text());m=old.Model('static-key');m.load_state_dict(torch.load(folder/'final.pt',weights_only=True)['model']);m.eval();assert old.sh(m)==j['model_sha'];z=np.load(folder/'eval.npz');N=0
for k,v in j['native'].items():
 if k=='cf':
  ids,f,g,y,yy,a,b=[z['cf_'+x] for x in ('ids','f','g','y','yy','a','b')];N+=check(y,f,2)+check(yy,g,2);assert np.array_equal(a,old.pred(m,ids,f,2,torch.device('cpu'))) and np.array_equal(b,old.pred(m,ids,g,2,torch.device('cpu')));assert ((a==y).all(1)&(b==yy).all(1)).sum()==v['both']
 else:
  ids,f,y,a=[z[k+'_'+q] for q in ('ids','f','y','pred')];p=int(k.split('-')[1]);N+=check(y,f,p);assert np.array_equal(a,old.pred(m,ids,f,p,torch.device('cpu')));assert (a==y).all(1).sum()==v['whole']
sc=0;z=np.load(folder/'scale.npz')
for k,v in j['scale'].items():
 ids,f,y,a=[z[k+'_'+q] for q in ('ids','f','y','a')];p=int(k.split('-')[1]);sc+=check(y,f,p);assert np.array_equal(a,old.pred(m,ids,f,p,torch.device('cpu')))
 if 'native'in v:
  g=z[k+'_g'];assert (g==y).all(1).sum()==v['own_refresh_from_input']['whole'] and (a==y).all(1).sum()==v['native']['whole']
 else:assert (a==y).all(1).sum()==v['whole']
out['p2-only-42']=dict(stage_labels=N,scale_labels=sc)
z=np.load(HERE/'p2_collision_raw.npz');res=json.loads((HERE/'p2_collision.json').read_text());sc=0
for mode,rr in res.items():
 for k,v in rr['banks'].items():
  p=int(k.split('-')[1]);kind=k.split('-')[2];prefix=mode+'_'+k+'_'
  if kind=='cf':
   f,g,y,yy=[z[prefix+a] for a in ('f','g','y','yy')];a,b=[z[prefix+x] for x in ('a','b')];sc+=check(y,f,p)+check(yy,g,p);nn,s=check_trace(a,f);sc+=nn;nn,s=check_trace(b,g);sc+=nn;assert ((a[:,-1]==y).all(1)&(b[:,-1]==yy).all(1)).sum()==v['both']
  else:
   f,y,tr=[z[prefix+a] for a in ('f','y','tr')];nn,s=check_trace(tr,f);sc+=nn+check(y,f,p);assert s==[(a['whole'],a['nodes']) for a in v['stages']]
   if mode!='greedy':assert all(len(np.unique(q))==len(q) for q in tr.reshape(-1,tr.shape[-1]))
out['p2_collision']=dict(all_stage_and_final_labels=sc)
(HERE/'verify.json').write_text(json.dumps(out,indent=2)+'\n')
print(out)
