import numpy as np,torch,math,json
from pathlib import Path
import run
from model_source import Model,HEADS,sh,xbits
from torch.nn import functional as F
OUT=Path(__file__).parent/'frozen_local';torch.set_num_threads(2)
m=Model('static-key');ck=torch.load(Path(__file__).parent/'initial.pt',weights_only=True);m.load_state_dict(ck['model']);m.eval();assert sh(m)==ck['model_hash']
@torch.no_grad()
def compute(x):
 h=m.e(x[:,0])
 for t in range(1,x.shape[1]):h=run.compose(m,h,x[:,t])
 z=run.read(m,h,x[:,0]);p=z.argmax(-1);key=x[:,0,:,:10];v=key.gather(1,p[...,None].expand(-1,-1,10));own=m.e(torch.cat((key,v),-1))
 return h,own,p.cpu().numpy()
@torch.no_grad()
def merge(qh,vh,x):
 block=m.block;B,N,D=qh.shape;a=block.n1(qh);ks=block.nk(m.key(x[...,:10]));va=block.n1(vh)
 def s(x):return x.reshape(B,N,HEADS,D//HEADS).transpose(1,2)
 q,k,v=s(block.q(a)),s(block.k(ks)),s(block.v(va));score=q@k.transpose(2,3)/math.sqrt(D//HEADS);arg=score[:,3].argmax(-1)
 o=F.scaled_dot_product_attention(q,k,v).transpose(1,2).reshape(B,N,D);h=qh+block.o(o);h=h+block.ff(block.n2(h))
 return run.read(m,h,x).argmax(-1).numpy(),arg.numpy()
def gen(n,L):
 B=64;r=np.random.default_rng(1015248+n*100+L);ids=r.choice(1024,n,replace=False);f=np.argsort(r.random((2,B,L,n)),axis=-1);ids=np.broadcast_to(ids,(B,n)).copy();ys=[];xs=[]
 for ff in f:
  y=np.broadcast_to(np.arange(n),(B,n)).copy()
  for t in range(L):y=np.take_along_axis(ff[:,t],y,1)
  ys.append(y);xs.append(torch.from_numpy(np.stack([xbits(ids,ff[:,t]) for t in range(L)],1)))
 return ids,f,ys,xs
r=[];raw={}
for n in (16,64):
 for L in (1,2,4,8):
  ids,f,(y,yy),(x,xx)=gen(n,L);qh,qfresh,p=compute(x);vh,vfresh,pp=compute(xx);truth=np.take_along_axis(yy,y,1);eligible=(p==y).all(1)&(pp==yy).all(1);key=f'{n}-{L}'
  rec=dict(n=n,L=L,eligible=int(eligible.sum()),rows={});raw[key+'_ids']=ids;raw[key+'_f']=f;raw[key+'_y']=y;raw[key+'_yy']=yy;raw[key+'_p']=p;raw[key+'_pp']=pp;raw[key+'_truth']=truth
  for aq,q in [('raw',qh),('fresh',qfresh)]:
   for av,v in [('raw',vh),('fresh',vfresh)]:
    pred,idx=merge(q,v,x[:,0]);ok=(pred==truth).all(1);qo=(idx==y).all(1)
    name=aq+'_'+av;rec['rows'][name]=dict(exact_all=int(ok.sum()),eligible_exact=int((ok&eligible).sum()),head_all=int(qo.sum()),head_eligible=int((qo&eligible).sum()),wrong_read_correct_head=int(((pred!=truth)&(idx==y)).sum()),query_correct=int((idx==y).sum()))
    raw[key+'_'+name+'_pred']=pred;raw[key+'_'+name+'_query']=idx
  r.append(rec);print(n,L,'eligible',rec['eligible'],[(k,v['eligible_exact'],v['head_eligible']) for k,v in rec['rows'].items()],flush=True)
(OUT/'roles.json').write_text(json.dumps(r,indent=2)+'\n');np.savez_compressed(OUT/'roles_raw.npz',**raw)
