import sys,argparse,torch
import numpy as np
from pathlib import Path
import run
from model_source import Model,sh,xbits
OUT=Path(__file__).parent
def gen(seed,b,n,L):
 r=np.random.default_rng(seed+991129);ids=np.stack([r.choice(1024,n,replace=False) for _ in range(b)]);f=np.argsort(r.random((b,L,n)),axis=-1);y=np.broadcast_to(np.arange(n),(b,n)).copy()
 for t in range(L):y=np.take_along_axis(f[:,t],y,1)
 return ids,f,y,np.stack([xbits(ids,f[:,t]) for t in range(L)],1)
import json
run.gen=gen
@torch.no_grad()
def evaluate(m,device,out,name,large=False,frozen=False):
 m.eval();res={};raw={}
 panels=[(16,16),(64,8),(64,16),(64,32)]
 if large:panels+=[(256,64),(256,128)]
 for n,L in panels:
  B=64 if n<=64 else 16
  ids,f,y,a=gen(1010000+n*100+L,B,n,L)
  # Changed final primitive: swap two images at deterministic random source positions; always changes whole function.
  g=f.copy();g[:,-1,:2]=g[:,-1,1::-1];yy=np.broadcast_to(np.arange(n),(B,n)).copy()
  for t in range(L):yy=np.take_along_axis(g[:,t],yy,1)
  aa=np.stack([xbits(ids,g[:,t]) for t in range(L)],1);assert (y!=yy).any(1).all()
  key=f'{n}-{L}';r={};raw[key+'_ids']=ids;raw[key+'_f']=f;raw[key+'_g']=g;raw[key+'_y']=y;raw[key+'_yy']=yy
  for mode in ('native','discrete','discrete_swap'):
   preds=[];stages=[];swap_preds=[]
   for xx in (a,aa):
    pp=[];ss=[];ww=[]
    for i in range(0,B,8 if n>=256 else B):
     z,rs,_=run.forward(m,torch.from_numpy(xx[i:i+(8 if n>=256 else B)]).to(device),mode,trace=True)
     pp.append(z.argmax(-1).cpu().numpy());ss.append(np.stack(rs,axis=1));ww.append(np.stack([run.score_swap(v) for v in z.cpu().numpy()]))
    preds.append(np.concatenate(pp));stages.append(np.concatenate(ss));swap_preds.append(np.concatenate(ww))
   p,q=preds;ok=(p==y).all(1);oq=(q==yy).all(1)
   sp,sq=swap_preds;sa=(sp==y).all(1);sb=(sq==yy).all(1)
   r[mode]=dict(final_swap_exact=int(sa.sum()),final_swap_both=int((sa&sb).sum()),exact=int(ok.sum()),changed_exact=int(oq.sum()),both=int((ok&oq).sum()),rows=int((p==y).sum()),N=B,attention_pair_ticks=2*B*n*n*(L-1),inference_decoder_pairs=(2*B*n*n*(L-1) if mode.startswith('discrete') else 2*B*n*n))
   for k,v in zip(('pred','changed','stage','changedstage','swappred','swapchanged'),(p,q,*stages,*swap_preds)):raw[key+'_'+mode+'_'+k]=v
  res[key]=r;print(name,key, {k:[v['exact'],v['both']] for k,v in r.items()},flush=True)
 np.savez_compressed(out/f'{name}_eval.npz',**raw);(out/f'{name}_eval.json').write_text(json.dumps(res,indent=2)+'\n')
 return res

# Reuse same verifier/decoder, panel scope limited to discriminating key-set dependence.
torch.set_num_threads(2)
p=argparse.ArgumentParser();p.add_argument('--checkpoint',required=True);p.add_argument('--name',required=True);q=p.parse_args()
m=Model('static-key');ck=torch.load(q.checkpoint,weights_only=True,map_location='cpu');m.load_state_dict(ck['model']);assert sh(m)==ck.get('model_hash',ck.get('hash'))
d=OUT/'independent_ids';d.mkdir(exist_ok=True)
evaluate(m,'cpu',d,q.name)
