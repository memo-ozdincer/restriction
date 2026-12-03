from run import *
import gzip
def replay(base,temp):
 h=np.load(P/f'T{temp}_train.npz',allow_pickle=False);pi=base['pi'];m=jax.tree.map(jnp.zeros_like,pi);v=jax.tree.map(jnp.zeros_like,pi);updates=0;records=[];max_p_error=0.;max_loss_error=0.
 @jax.jit
 def getprobs(p,states,ac):
  logits=pp.net(p,states);return jnp.exp(jax.nn.log_softmax(logits)[jnp.arange(CHUNK),ac]),jnp.exp(jax.nn.log_softmax(logits/temp)[jnp.arange(CHUNK),ac])
 @jax.jit
 def loss_grad(p,states,act,ww):
  def loss(a):return -jnp.sum(jax.nn.log_softmax(pp.net(a,states)/temp)[jnp.arange(CHUNK),act]*ww)/R
  return jax.value_and_grad(loss)(p)
 @jax.jit
 def step(p,g,m,v,n):return pp.adam(p,g,m,v,n,LR)
 def probs(p,ss,ac):
  out=[];outT=[]
  for start in range(0,len(ss),CHUNK):
   s=ss[start:start+CHUNK];a=ac[start:start+CHUNK];n=len(s);ZZ=np.full(CHUNK,pp.ROOT,np.uint32);AC=np.zeros(CHUNK,np.int32);ZZ[:n]=s;AC[:n]=a;x,y=getprobs(p,jnp.asarray(unpack(ZZ)),jnp.asarray(AC));out.extend(np.asarray(x)[:n]);outT.extend(np.asarray(y)[:n])
  return np.array(out),np.array(outT)
 for i in range(STEPS):
  st=h['states'][i];ac=h['actions'][i];pr=h['prob'][i];adv=h['advantage'][i];valid=ac>=0;allss=st[valid];allaa=ac[valid];allpre,preT=probs(pi,allss,allaa);max_p_error=max(max_p_error,float(np.max(np.abs(preT-pr[valid]))))
  nxt=np.empty_like(allss)
  for ai,(u,z) in enumerate(pp.ACT):
   q=allaa==ai;nxt[q]=allss[q]^(((allss[q]>>(u*5))&31)<<(z*5))
  desc=pp.dist[nxt].astype(int)+1==pp.dist[allss].astype(int);rare=(allpre<.001)&desc
  adv_all=np.repeat(adv[:,None],H,1)[valid];trj=np.repeat(np.arange(R)[:,None],H,1)[valid];tick=np.tile(np.arange(H),(R,1))[valid]
  grad_mask=valid&np.repeat((adv!=0)[:,None],H,1);ss=st[grad_mask];aa=ac[grad_mask];ww=np.repeat(adv[:,None],H,1)[grad_mask];g=jax.tree.map(jnp.zeros_like,pi);ls=0.
  for start in range(0,len(ss),CHUNK):
   z=ss[start:start+CHUNK];a=aa[start:start+CHUNK];wt=ww[start:start+CHUNK];n=len(z);ZZ=np.full(CHUNK,pp.ROOT,np.uint32);AC=np.zeros(CHUNK,np.int32);WW=np.zeros(CHUNK,np.float32);ZZ[:n]=z;AC[:n]=a;WW[:n]=wt;loss,grad=loss_grad(pi,jnp.asarray(unpack(ZZ)),jnp.asarray(AC),jnp.asarray(WW));ls+=float(loss);g=jax.tree.map(lambda a,b:a+b,g,grad)
  if len(ss):pi,m,v=step(pi,g,m,v,jnp.array(updates));updates+=1
  max_loss_error=max(max_loss_error,abs(float(h['loss'][i])-ls));post,_=probs(pi,allss[rare],allaa[rare]);ids=np.flatnonzero(rare)
  for ix,z in zip(ids,post):
   j=int(trj[ix]);records.append(dict(update=i,trajectory=j,tick=int(tick[ix]),state=int(allss[ix]),action=int(allaa[ix]),distance=int(pp.dist[allss[ix]]),pre_native=float(allpre[ix]),pre_sample=float(preT[ix]),advantage=float(adv_all[ix]),immediate=float(z),length=int(h['length'][i,j]),terminal_return=float(h['terminal_return'][i,j])))
 final,_=probs(pi,np.array([x['state'] for x in records],np.uint32),np.array([x['action'] for x in records],np.int8))
 for r,z in zip(records,final):r['final']=float(z)
 saved=np.load(P/f'T{temp}_policy.npz',allow_pickle=False);maxweight=max(float(np.max(np.abs(np.asarray(v)-saved[k+'_'+q]))) for k,w in pi.items() for q,v in w.items());summary={}
 assert maxweight<1e-6 and max_loss_error<1e-5 and max_p_error<1e-5,(maxweight,max_loss_error,max_p_error)
 for name,rr in [('all',records),('positive',[r for r in records if r['advantage']>0]),('negative',[r for r in records if r['advantage']<0]),('zero',[r for r in records if r['advantage']==0])]:
  summary[name]=dict(n=len(rr),unique_state_action=len(set((r['state'],r['action']) for r in rr)),immediate_increase=sum(r['immediate']>r['pre_native'] for r in rr),final_increase=sum(r['final']>r['pre_native'] for r in rr),median_pre=np.median([r['pre_native'] for r in rr]).item() if rr else None,median_immediate_ratio=np.median([r['immediate']/r['pre_native'] for r in rr]).item() if rr else None,median_final_ratio=np.median([r['final']/r['pre_native'] for r in rr]).item() if rr else None)
 return dict(summary=summary,max_weight_error=maxweight,max_loss_error=max_loss_error,max_p_error=max_p_error,records=records)
def main():
 t=time.time();w,meta=pp.b.read_checkpoint(pp.R/'trained_models/Card_5/identity-mix/alphacnot_5ALL_id.pkl',5);base=jax.tree.map(jnp.asarray,w);out={}
 for temp in (1,4):
  out[f'T{temp}']=replay(base,temp);print(temp,out[f'T{temp}']['summary'],'errors',[(k,v) for k,v in out[f'T{temp}'].items() if k.startswith('max')],flush=True)
 with gzip.open(P/'replay.json.gz','wt') as f:json.dump(dict(result=out,wall=time.time()-t,source_sha256=digest(__file__)),f)
if __name__=='__main__':main()
