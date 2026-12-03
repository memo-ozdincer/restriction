from pathlib import Path
import numpy as np,json,time,argparse,itertools,gzip
from base_train import logits,backward,adam,save
P=Path(__file__).resolve().parent;B=16;G=128;R=B*G;H=6;STEPS=160;SEED=812603
MODES=('T1','T4','T8','failure');ACT=list(itertools.permutations(range(4),2))
class Node:
 __slots__=('s','kids','rem')
 def __init__(self,s):self.s=int(s);self.kids={};self.rem=0.
def scores(n,lp):
 z=lp[n.s].copy()
 for a,ch in n.kids.items():z[a]+=ch.rem
 return z
def choose(z,u):
 p=np.exp(z-z.max());c=np.cumsum(p);return min(int(np.searchsorted(c,u*c[-1],side='right')),len(p)-1)
def insert(n,seq,T,lp):
 chain=[n]
 for a in seq:
  if a not in n.kids:n.kids[a]=Node(T[n.s,a])
  n=n.kids[a];chain.append(n)
 assert n.rem==0 and not n.kids;n.rem=-np.inf
 for q in chain[-2::-1]:
  old=q.rem;q.rem=float(np.logaddexp.reduce(scores(q,lp)));assert q.rem<=old+1e-10
def f_sample(roots,budget,T,packed,goal,forbid,lp,cdf,U):
 st=np.full((R,H),-1,np.int32);ac=np.full((R,H),-1,np.int8);pr=np.zeros((R,H),np.float32);valid=np.ones(R,bool);success=np.zeros(R,bool);rem=np.zeros(R);excluded=np.zeros(B,np.int32);invalid_repeats=np.zeros(B,np.int32);trie_nodes=np.zeros(B,np.int32);cnt=0
 for j in range(B):
  tr=Node(roots[j]);seen_invalid=set();seen_failed=set();edges=set()
  for k in range(j*G,(j+1)*G):
   s=int(roots[j]);node=tr;rem[k]=tr.rem;p=[];isvalid=True;u=U[k];real=int(packed[s])
   for t in range(int(budget[j])):
    st[k,t]=s
    if node is None:a=int(np.searchsorted(cdf[s],u[t],side='right'))
    else:a=choose(scores(node,lp),u[t]);node=node.kids.get(a)
    ac[k,t]=a;pr[k,t]=np.exp(lp[s,a]);p.append(a);s=int(T[s,a]);isvalid &= not forbid[s]
    i,b=ACT[a];real ^= ((real>>(4*i))&15)<<(4*b)
    if s==goal:break
   assert real==int(packed[s]);valid[k]=isvalid;success[k]=s==goal
   key=tuple(p);cnt+=len(p)
   if not isvalid:
    invalid_repeats[j]+=int(key in seen_invalid);seen_invalid.add(key)
   elif s!=goal:
    assert key not in seen_failed;insert(tr,p,T,lp);seen_failed.add(key);excluded[j]+=1
    for t in range(1,len(p)+1):edges.add(tuple(p[:t]))
  trie_nodes[j]=len(edges)+1
 return st,ac,pr,success,valid,rem,excluded,invalid_repeats,trie_nodes,cnt
def o_sample(roots,budget,T,goal,forbid,p,cdf,U):
 cur=np.repeat(roots,G);limits=np.repeat(budget,G);valid=np.ones(R,bool);success=np.zeros(R,bool);done=np.zeros(R,bool)
 st=np.full((R,H),-1,np.int32);ac=np.full((R,H),-1,np.int8);pr=np.zeros((R,H),np.float32)
 for t in range(H):
  ii=np.flatnonzero(~done&(t<limits));ss=cur[ii];aa=(U[ii,t,None]>cdf[ss]).sum(1);nxt=T[ss,aa];st[ii,t]=ss;ac[ii,t]=aa;pr[ii,t]=p[ss,aa];cur[ii]=nxt;valid[ii]&=~forbid[nxt];success[ii]|=nxt==goal;done[ii]|=nxt==goal
 return st,ac,pr,success,valid,np.zeros(R),np.zeros(B,np.int32),np.zeros(B,np.int32),np.zeros(B,np.int32),int((ac>=0).sum())
def train(mode):
 t0=time.monotonic();d=np.load(P/'train.npz');X=d['states'];T=d['T'];packed=d['packed'];hard=d['train'];hb=d['budget'];easy=d['easy'];eb=d['easy_budget'];forbid=np.zeros(len(X),bool);forbid[d['forbid']]=True;goal=int(d['goal']);w={k:v.copy() for k,v in dict(np.load(P/'weights.npz')).items()}
 m={k:np.zeros_like(v) for k,v in w.items()};v={k:np.zeros_like(v) for k,v in w.items()};temp=int(mode[1:]) if mode!='failure' else 1;opt=0;rows=[];witness=[];nlogical=nunique=nbwd=0;total_trie_nodes=0;total_excluded=0;total_trie_actions=0
 q=P/mode;q.mkdir(exist_ok=True);save(w,q/'initial.npz')
 allac=np.full((STEPS,B,G,H),-1,np.int8);allroots=np.empty((STEPS,B),np.int32);allbud=np.empty((STEPS,B),np.int8);allsuccess=np.zeros((STEPS,B,G),bool);allvalid=np.zeros_like(allsuccess);allrem=np.zeros((STEPS,B,G))
 for it in range(STEPS):
  rng=np.random.default_rng(SEED+it);h=rng.integers(len(hard),size=8);e=rng.integers(len(easy),size=8);roots=np.r_[hard[h],easy[e]];budget=np.r_[hb[h],eb[e]];U=rng.random((R,H))
  z=logits(w,X);lf=(z/temp).astype(np.float64);lf-=np.logaddexp.reduce(lf,axis=1)[:,None];p=np.exp(lf);cdf=np.cumsum(p,axis=1);cdf[:,-1]=1
  if mode=='failure':st,ac,pr,success,valid,rem,excl,invrep,tn,lc=f_sample(roots,budget,T,packed,goal,forbid,lf,cdf,U);total_trie_nodes+=int(tn.sum());total_excluded+=int(excl.sum());total_trie_actions+=lc
  else:st,ac,pr,success,valid,rem,excl,invrep,tn,lc=o_sample(roots,budget,T,goal,forbid,p,cdf,U)
  allac[it]=ac.reshape(B,G,H);allroots[it]=roots;allbud[it]=budget;allsuccess[it]=success.reshape(B,G);allvalid[it]=valid.reshape(B,G);allrem[it]=rem.reshape(B,G)
  ss=success.reshape(B,G);vv=valid.reshape(B,G);nr=vv.sum(1);hit=(ss&vv).sum(1);mu=hit/np.maximum(nr,1);std=np.sqrt(mu*(1-mu));mixed=(hit>0)&(hit<nr);adv=((ss-mu[:,None])/(std[:,None]+1e-8)*vv*mixed[:,None]).astype('f').ravel()
  active=ac>=0;assert lc==int(active.sum());nlogical+=lc;nunique+=len(X);use=active&(adv[:,None]!=0);states=st[use];actions=ac[use];weights=np.broadcast_to(adv[:,None],ac.shape)[use];count=np.zeros((len(X),12),np.float32);np.add.at(count,(states,actions),weights);members=np.flatnonzero(np.any(count!=0,axis=1));tot=count[members].sum(1,keepdims=True);g=((p[members]*tot-count[members])/(R*temp)).astype('f')
  if len(members):
   assert not forbid[members].any();grads=backward(w,X[members],g);opt+=1;adam(w,grads,m,v,opt);nbwd+=len(members)
  for j in range(B):
   ix=[j*G];hh=np.flatnonzero(ss[j]&vv[j])
   if len(hh):ix.append(j*G+int(hh[0]))
   for k in sorted(set(ix)):
    witness.append(dict(update=it,group=j,hard=j<8,root=int(roots[j]),budget=int(budget[j]),rollout=k-j*G,states=st[k].tolist(),actions=ac[k].tolist(),native_or_tempered_prob=pr[k].tolist(),valid=bool(valid[k]),success=bool(success[k]),advantage=float(adv[k]),log_remaining=float(rem[k])))
  rows.append(dict(update=it,roots=roots.tolist(),budget=budget.tolist(),success=ss.sum(1).tolist(),valid_success=hit.tolist(),valid=nr.tolist(),mixed=mixed.tolist(),excluded=excl.tolist(),invalid_repeat=invrep.tolist(),trie_nodes=tn.tolist(),logical=lc,backward_states=len(members),updates=opt,seconds=time.monotonic()-t0))
  if it%20==0 or it==STEPS-1:
   print(mode,it+1,'hard',sum(hit[:8]),'easy',sum(hit[8:]),'hard cumulative',sum(sum(r['valid_success'][:8]) for r in rows),'mixed hard',sum(mixed[:8]),'sec',round(time.monotonic()-t0,1),flush=True)
   save(w,q/'latest.npz');(q/'summary.json').write_text(json.dumps(dict(mode=mode,rows=rows,logical=nlogical,actual_policy_rows=nunique,backward_states=nbwd,updates=opt,trie_nodes=total_trie_nodes,trie_valid_failed_exclusions=total_excluded,trie_actions=total_trie_actions,wall=time.monotonic()-t0)))
   with gzip.GzipFile(q/'witness.json.gz','wb',mtime=0) as f:f.write(json.dumps(witness,separators=(',',':')).encode())
 save(w,q/'final.npz');np.savez_compressed(q/'raw.npz',actions=allac,roots=allroots,budgets=allbud,success=allsuccess,valid=allvalid,log_remaining=allrem)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=MODES);a=p.parse_args();train(a.mode)
