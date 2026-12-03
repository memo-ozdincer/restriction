from pathlib import Path
import json
import numpy as np,torch
import baseline as b
from sample import run
P=Path(__file__).resolve().parent
def met(a,m,r,l,y,identity,n,c):
 uniq=[];dups=0;failed=0;forbid_viol=0
 for i in range(len(a)):
  for h in (0,1):
   bad=set();allset=set()
   for j in range(h*64,(h+1)*64):
    x=tuple(a[i,j]);dups+=x in bad
    if not r[i,j]:bad.add(x);failed+=1
    allset.add(x)
   uniq.append(len(allset))
 return dict(success=int(r.sum()),nonidentity_success=int(r[~identity].sum()),nonidentity_groups=int((r[~identity].sum(1)>0).sum()),mixed=int(((r.sum(1)>0)&(r.sum(1)<128)).sum()),unique_per_history=float(np.mean(uniq)),repeat_failed=dups,failed=failed,median_final_log_allowed_mass=float(np.median(l[:,[63,127]])),min_log_allowed_mass=float(l.min()),trie_recomputes=int(c[0]),row_draws=int(c[1]),excluded=int(c[2]))
def main():
 torch.set_num_threads(1);m=b.Model('static-key');ck=torch.load(P/'source.pt',weights_only=True,map_location='cpu');m.load_state_dict(ck['model']);assert b.sh(m)==ck['model_hash']
 ev={};raw={}
 for n in (4,6):
  ids,f,y=b.gen(np.random.default_rng(661015+n),128,n,2);x=torch.from_numpy(b.xbits(ids,f));rng=np.random.default_rng(661115+n);u=rng.random((2,128,128,n));identity=np.all(y==np.arange(n),axis=1)
  with torch.no_grad():z=m(x,1,trace=True).numpy()
  for k,v in [('ids',ids),('f',f),('y',y),('uniform',u),('logits',z)]:raw[f'{n}_{k}']=v
  for mode,temp,name in ((0,1,'ordinary'),(0,4,'T4'),(1,1,'failure'),(2,1,'all')):
   for p in (1,2):
    yy=f if p==1 else y;id0=np.all(yy==np.arange(n),axis=1);a,mm,r,l,c=run(z[:,p-1],u[p-1],yy,mode,temp);key=f'{n}-{p}-{name}';ev[key]=met(a,mm,r,l,yy,id0,n,c)
    for k,v in [('action',a),('reward',r),('logmass',l)]:raw[key+'_'+k]=v
    print(key,ev[key],flush=True)
 ok=ev['6-2-failure']['nonidentity_success']>=4 and ev['6-2-failure']['nonidentity_groups']>=2
 (P/'gate.json').write_text(json.dumps(dict(ok=ok,source=ck['model_hash'],results=ev),indent=2)+'\n');np.savez_compressed(P/'gate_raw.npz',**raw)
 print('GATE',ok)
if __name__=='__main__':main()
