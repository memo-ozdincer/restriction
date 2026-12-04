import argparse,sys,json,time,hashlib
from pathlib import Path
import numpy as np
MODES=('signed','pos','firstonly','dual','negmemless','bothmemless')
def norm(d):return float(np.sqrt(sum(np.sum(x.astype('d')**2) for x in d.values())))
def inner(a,b):return float(sum(np.sum(x.astype('d')*b[k]) for k,x in a.items()))
def subtract(a,b):return {k:x-b[k] for k,x in a.items()}
def copy(w):return {k:x.copy() for k,x in w.items()}
def main(src,out,mode,seed):
 sys.path.insert(0,str(src));import train as tr;import base_train as bt;import evaluate as ev
 d=np.load(src/'train.npz');X=d['states'];T=d['T'];packed=d['packed'];goal=int(d['goal']);hard=d['train'];hb=d['budget'];easy=d['easy'];eb=d['easy_budget'];forbid=np.zeros(len(X),bool);forbid[d['forbid']]=True
 w=dict(np.load(src/'failure/initial.npz'));base=copy(w);bt.LR=4e-5;zeros=lambda:{k:np.zeros_like(x) for k,x in w.items()}
 ms,vs,mp,vp,mn,vn=(zeros() for _ in range(6));B,G,R,H,STEPS=tr.B,tr.G,tr.R,tr.H,tr.STEPS
 allac=np.full((STEPS,B,G,H),-1,np.int8);allroots=np.empty((STEPS,B),np.int32);allbud=np.empty((STEPS,B),np.int8);allsuccess=np.zeros((STEPS,B,G),bool);allvalid=np.zeros_like(allsuccess)
 hist=[];evals={'0':ev.metrics(w)};opt=0;t0=time.monotonic();bwdrows=0
 for i in range(STEPS):
  rng=np.random.default_rng(seed+i);h=rng.integers(len(hard),size=8);e=rng.integers(len(easy),size=8);roots=np.r_[hard[h],easy[e]];budget=np.r_[hb[h],eb[e]];U=rng.random((R,H))
  z=bt.logits(w,X);lf=z.astype('d');lf-=np.logaddexp.reduce(lf,axis=1)[:,None];p=np.exp(lf);cdf=np.cumsum(p,axis=1);cdf[:,-1]=1
  st,ac,pr,success,valid,rem,excl,invrep,tn,lc=tr.f_sample(roots,budget,T,packed,goal,forbid,lf,cdf,U)
  allac[i]=ac.reshape(B,G,H);allroots[i]=roots;allbud[i]=budget;allsuccess[i]=success.reshape(B,G);allvalid[i]=valid.reshape(B,G)
  ss=success.reshape(B,G);vv=valid.reshape(B,G);nr=vv.sum(1);hit=(ss&vv).sum(1);mu=hit/np.maximum(nr,1);std=np.sqrt(mu*(1-mu));mixed=(hit>0)&(hit<nr);adv=((ss-mu[:,None])/(std[:,None]+1e-8)*vv*mixed[:,None]).astype('f').ravel()
  active=ac>=0;assert lc==int(active.sum());use=active&(adv[:,None]!=0);states=st[use];actions=ac[use];weights=np.broadcast_to(adv[:,None],ac.shape)[use];c=np.zeros((len(X),12),np.float32);np.add.at(c,(states,actions),weights)
  cp=np.zeros_like(c);cn=np.zeros_like(c);np.add.at(cp,(states,actions),np.maximum(weights,0));np.add.at(cn,(states,actions),np.minimum(weights,0));members=np.flatnonzero(np.any(c!=0,axis=1))
  row=dict(update=i+1,roots=roots.tolist(),budgets=budget.tolist(),valid=nr.tolist(),valid_success=hit.tolist(),mixed=mixed.tolist(),logical=lc,excluded=excl.tolist(),invalid_repeat=invrep.tolist(),trie_nodes=tn.tolist(),actual_backward_rows=0)
  if len(members):
   assert not forbid[members].any()
   # Exact baseline signed gradient; split gradients independently on union so cancellation doesn't erase components.
   union=np.flatnonzero(np.any(cp!=0,axis=1)|np.any(cn!=0,axis=1))
   assert not forbid[union].any()
   gl=lambda cc,rr:((p[rr]*cc[rr].sum(1,keepdims=True)-cc[rr])/R).astype('f')
   gs=bt.backward(w,X[members],gl(c,members));gp=bt.backward(w,X[union],gl(cp,union));gn=bt.backward(w,X[union],gl(cn,union));opt+=1;bwdrows+=len(members)+2*len(union)
   old=copy(w);ab1=1-.9**opt;ab2=1-.99**opt;posstep={};negstep={}
   # Always update shadow component moments for diagnostics. Source signed branch uses exact original Adam.
   for k in w:
    mp[k]*=.9;mp[k]+=.1*gp[k];vp[k]*=.99;vp[k]+=.01*gp[k]*gp[k]
    mn[k]*=.9;mn[k]+=.1*gn[k];vn[k]*=.99;vn[k]+=.01*gn[k]*gn[k]
   if mode=='signed':
    bt.adam(w,gs,ms,vs,opt)
    for k in w:posstep[k]=(mp[k]/ab1)/(np.sqrt(vs[k]/ab2)+1e-5);negstep[k]=(mn[k]/ab1)/(np.sqrt(vs[k]/ab2)+1e-5)
   elif mode=='pos':
    bt.adam(w,gp,ms,vs,opt)
    for k in w:posstep[k]=(mp[k]/ab1)/(np.sqrt(vp[k]/ab2)+1e-5);negstep[k]=np.zeros_like(w[k])
   else:
    for k in w:
     vs[k]*=.99;vs[k]+=.01*gs[k]*gs[k]
     denomS=np.sqrt(vs[k]/ab2)+1e-5;denomP=np.sqrt(vp[k]/ab2)+1e-5;denomN=np.sqrt(vn[k]/ab2)+1e-5
     posstep[k]=(mp[k]/ab1)/(denomS if mode=='firstonly' else denomP)
     if mode=='firstonly':negstep[k]=(.1/ab1)*gn[k]/denomS
     elif mode=='dual':negstep[k]=(mn[k]/ab1)/denomN
     elif mode=='negmemless':negstep[k]=(.1/ab1)*gn[k]/denomN
     elif mode=='bothmemless':negstep[k]=(.1/ab1)*gn[k]/(np.abs(gn[k])+1e-5)
     w[k]-=bt.LR*(posstep[k]+negstep[k])+1e-6*w[k]
   row.update(grad_signed=norm(gs),grad_pos=norm(gp),grad_neg=norm(gn),grad_cos=inner(gp,gn)/max(norm(gp)*norm(gn),1e-30),split_residual=norm(subtract(gs,{k:gp[k]+gn[k] for k in w})),moment_pos=norm(mp),moment_neg=norm(mn),second_pos=norm(vp),second_neg=norm(vn),second_signed=norm(vs),normalized_pos_step=bt.LR*norm(posstep),normalized_neg_step=bt.LR*norm(negstep),component_cos=inner(posstep,negstep)/max(norm(posstep)*norm(negstep),1e-30),actual_delta=norm(subtract(w,old)),net_displacement=norm(subtract(w,base)),actual_backward_rows=len(members)+2*len(union),optimizer_step=opt)
  else:row.update(optimizer_step=opt,actual_delta=0.,net_displacement=norm(subtract(w,base)))
  hist.append(row)
  if (i+1)%20==0:
   evals[str(i+1)]=ev.metrics(w);print(mode,seed,i+1,'rare',evals[str(i+1)]['test']['mean'],'all',evals[str(i+1)]['all']['mean'],'time',time.monotonic()-t0,flush=True)
 bt.save(w,out/'final.npz')
 np.savez_compressed(out/'raw.npz',actions=allac,roots=allroots,budgets=allbud,success=allsuccess,valid=allvalid)
 if mode=='signed' and seed==812603:
  original=out.parent/'results/signed-812603'
  a=np.load(original/'raw.npz');assert all(np.array_equal(a[k],x) for k,x in [('actions',allac),('roots',allroots),('budgets',allbud),('success',allsuccess),('valid',allvalid)])
  fw=np.load(original/'final.npz');assert all(np.array_equal(fw[k],w[k]) for k in fw.files)
 (out/'report.json').write_text(json.dumps(dict(mode=mode,seed=seed,steps=STEPS,wall=time.monotonic()-t0,physical_proposals=int(allvalid.size),actual_policy_rows=STEPS*len(X),backward_rows=bwdrows,updates=opt,history=hist,metrics=evals),indent=2)+'\n')
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--source',type=Path,required=True);a.add_argument('--out',type=Path,required=True);a.add_argument('--mode',choices=MODES,required=True);a.add_argument('--seed',type=int,required=True);p=a.parse_args();p.out.mkdir(parents=True,exist_ok=False);main(p.source.resolve(),p.out,p.mode,p.seed)
