from pathlib import Path
import sys,json,numpy as np,time
P=Path(__file__).resolve().parent;A=P.parent/'paper2_automated_certification_20261203';sys.path.insert(0,str(A));from synthesize import dyadic,Q,mul,shift,add,tanh_bound,contain,lin,hashfile
from wave import src
s=2;a=(1,0);c=1;r=json.load(open(P/'wave-2-10-1.json'));assert r['proof']['proved'];p,w=src(s,a,c);assert hashfile(p)==r['source_sha'];B=np.array(r['B'][-1]);S,N=w['self'],w['near'];off=np.array([*a,0,0])@w['obs']+w['bias'];mid=B.mean(0);h0=np.random.default_rng(121307).uniform(-1.00002,1.00002,(4096,16));h=h0.copy()
F=lambda z:np.tanh(z@S+mid@N+off)
for t in range(512):h=F(h)
wrong=(h@w['sum']+w['sum_b'][0]>=0)|(h@w['carry']+w['carry_b'][0]<=0);res=np.max(np.abs(F(h)-h),1);picks=np.flatnonzero(wrong&(res<1e-7));seen=[];proofs=[];w0={k:dyadic(v) for k,v in w.items()};e=Q('1e-5');R=Q('1.00002');cv=lambda x:tuple(tuple(Q(str(z)) for z in y) for y in x);pre=cv(B)
ob=tuple(sum(Q(v)*w0['obs'][j][i] for j,v in enumerate([*a,0,0]))+w0['bias'][i] for i in range(16))
def exact(x):
 z=shift(add(mul(x,w0['self']),mul(pre,w0['near'])),ob);return tuple(tuple(tanh_bound(v,bool(i))+(-e if i==0 else e) for v in row) for i,row in enumerate(z))
def md(x,k):return shift(mul(x,tuple((v,) for v in w0[k])),(w0[k+'_b'][0],))
for j in picks:
 if any(np.max(np.abs(h[j]-v))<1e-5 for v in seen):continue
 seen.append(h[j]);box=cv(np.clip(np.stack([h[j]-1e-4,h[j]+1e-4]),-float(R),float(R)))
 for k in range(100):
  z=exact(box)
  if contain(z,box):break
  box=(tuple(max(-R,min(v,u-Q('1e-6'))) for v,u in zip(box[0],z[0])),tuple(min(R,max(v,u+Q('1e-6'))) for v,u in zip(box[1],z[1])))
 else:continue
 sm,ca=md(box,'sum'),md(box,'carry');ok=(sm[0][0]>0 or ca[1][0]<0) and contain(z,box);proofs.append(dict(index=int(j),proved=ok,box=[[str(v) for v in q] for q in box],image=[[str(v) for v in q] for q in z],sum_logits=[[str(v) for v in q] for q in sm],carry_logits=[[str(v) for v in q] for q in ca],entry_start=h0[j].tolist(),end=h[j].tolist(),max_residual=float(res[j])))
 if len(seen)>=8:break
out=dict(stream=s,tag=a,carry=c,source_sha=hashfile(p),n=len(h),wrong=int(wrong.sum()),wrong_stable=int(len(picks)),max_residual=float(res.max()),proofs=proofs);(P/'same_context.json').write_text(json.dumps(out,indent=2)+'\n');print({k:v for k,v in out.items() if k!='proofs'},[(z['index'],z['proved']) for z in proofs]);np.savez_compressed(P/'same_context.npz',initial=h0,final=h,wrong=wrong,residual=res)
