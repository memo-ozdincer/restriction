import numpy as np,json,hashlib,time
from pathlib import Path
P=Path(__file__).resolve().parent
src=P.parent/'rl/gate_raw.npz';z=np.load(src)
def quant(x):
 x=np.asarray(x);return dict(min=float(x.min()),q10=float(np.quantile(x,.1)),median=float(np.median(x)),q90=float(np.quantile(x,.9)),max=float(x.max()))
def main():
 report={};raw={};t=time.time()
 for n in (4,6):
  arr=np.indices([n]*n,dtype=np.int16).reshape(n,-1).T;pw=n**np.arange(n-1,-1,-1)
  for p in (1,2):
   key=f'{n}-{p}';ll=z[f'{n}_logits'][:,p-1].astype(np.float64);ll-=ll.max(-1,keepdims=True);pr=np.exp(ll);pr/=pr.sum(-1,keepdims=True);logp=np.log(pr)
   f=z[f'{n}_f'];target=f if p==1 else z[f'{n}_y'];acts=z[f'{key}-failure_action'];reward=z[f'{key}-failure_reward'];lm=z[f'{key}-failure_logmass']
   # y is exact f²; independent check.
   assert np.array_equal(z[f'{n}_y'],np.take_along_axis(f,f,axis=1))
   indep=~(target==np.arange(n)[None,:]).all(1)
   Z=np.empty((128,128));Ptrue=np.empty(128);Gnorm=np.empty(128)
   for i in range(128):
    lp=logp[i,np.arange(n)[None,:],arr].sum(1);v=np.exp(lp);assert abs(v.sum()-1)<1e-10
    ti=int(target[i]@pw);Ptrue[i]=v[ti]
    Gnorm[i]=Ptrue[i]*np.linalg.norm(np.eye(n)[target[i]]-pr[i])
    for start in (0,64):
     legal=np.ones(len(v),bool)
     for j in range(start,start+64):
      m=v[legal].sum();Z[i,j]=m;a=int(acts[i,j]@pw);assert legal[a],(n,p,i,j)
      correct=int(a==ti);assert correct==reward[i,j]
      if not correct:legal[a]=False
   assert np.max(np.abs(np.log(Z)-lm))<1e-7,(key,np.max(np.abs(np.log(Z)-lm)))
   q=Ptrue[:,None]/Z;assert q.max()<=1+1e-9
   vr=(Z-Ptrue[:,None])/(1-Ptrue[:,None]).clip(min=1e-300);vr=np.maximum(0,vr)
   # For p near exactly1, formula is numerically undefined; only include nonidentity p2 below; logmass still verified.
   selected=indep if p==2 else np.ones(128,bool)
   successes=reward[selected];is_mass=(Z*reward)[selected];pp=Ptrue[selected]
   row=dict(n=n,p=p,selected_roots=int(selected.sum()),verified_masses=int(Z.size),max_logmass_error=float(np.max(np.abs(np.log(Z)-lm))),true_p=quant(pp),conditional_q=quant(q[selected].ravel()),allowed_Z=quant(Z[selected].ravel()),variance_ratio=quant(vr[selected].ravel()),gradient_norm=quant(Gnorm[selected]),actual_successes=int(successes.sum()),unconditional_successes=int(z[f'{key}-ordinary_reward'][selected].sum()),is_estimate_mean=float(is_mass.mean()),exact_mean_p=float(pp.mean()),retained_success_mass=float(is_mass.sum()))
   best=int(np.argmax(np.where(selected,q.max(1),-1)));jj=int(np.argmax(q[best]));row['max_q_witness']=dict(root_index=best,ids=z[f'{n}_ids'][best].tolist(),map=f[best].tolist(),target=target[best].tolist(),step=jj,original_p=float(Ptrue[best]),conditional_p=float(q[best,jj]),allowed_mass=float(Z[best,jj]),actual_reward=int(reward[best,jj]),gradient_norm=float(Gnorm[best]))
   report[key]=row;raw[key+'_Z']=Z;raw[key+'_p']=Ptrue;raw[key+'_conditional']=q;raw[key+'_gradient_norm']=Gnorm
   print(key,row,flush=True)
 with src.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
 (P/'results.json').write_text(json.dumps(dict(source_sha256=h,results=report,seconds=time.time()-t),indent=2)+'\n');np.savez_compressed(P/'raw.npz',**raw)
if __name__=='__main__':main()
