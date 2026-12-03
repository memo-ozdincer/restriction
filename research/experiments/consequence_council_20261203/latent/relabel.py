import argparse,json,time,os
from pathlib import Path
import numpy as np,torch
import run
from model_source import Model,xbits,sh
def gen(seed,b,n,L):
 r=np.random.default_rng(seed+1442111);ids=np.stack([r.choice(1024,n,replace=False) for _ in range(b)]);f=np.argsort(r.random((b,L,n)),axis=-1);y=np.broadcast_to(np.arange(n),(b,n)).copy()
 for t in range(L):y=np.take_along_axis(f[:,t],y,1)
 return ids,f,y,np.stack([xbits(ids,f[:,t]) for t in range(L)],1)
run.gen=gen
@torch.no_grad()
def hidden(d,x):
 h=d.e(x[:,0])
 for t in range(1,x.shape[1]-1):h=run.compose(d,h,x[:,t])
 p=run.read(d,h,x[:,0]).argmax(-1)
 return h.detach(),p.cpu().numpy()
def train(m,d,mode,steps,device,out):
 m.train();d.eval();opt=torch.optim.AdamW(m.parameters(),lr=3e-4);trace=[];samples=[];t0=time.monotonic();L=32 if mode=='direct32' else 64
 for u in range(steps):
  ix=9500+u;ids,f,y,a=gen(730000+ix,64,16,L);x=torch.from_numpy(a).to(device)
  if mode=='direct32':
   z=run.forward(m,x,'native')[0];g=None;target=y;gtruth=None;alternate=None;ranks=[]
  else:
   h,g=hidden(d,x);gtruth=f[:,0].copy()
   for t in range(1,L-1):gtruth=np.take_along_axis(f[:,t],gtruth,1)
   alt=np.take_along_axis(f[:,-1],g,1);target=alt if mode=='relabel' else y
   alternate=y if mode=='relabel' else alt
   z=run.read(m,run.compose(m,h,x[:,-1]),x[:,0]);ranks=[len(np.unique(row)) for row in g]
  yy=torch.from_numpy(target).to(device);lp=z.log_softmax(-1);pr=lp.detach().exp()
  uni=torch.tensor(np.random.default_rng(310000+ix).random((64,16,32)),device=device,dtype=z.dtype)
  acts=torch.searchsorted(pr.cumsum(-1).contiguous(),uni.contiguous()).clamp_max(15)
  r=(acts==yy[...,None]).float();adv=r-r.mean(-1,keepdim=True);loss=-(lp.gather(-1,acts)*adv).mean()
  opt.zero_grad(set_to_none=True);loss.backward();opt.step()
  pred=pr.argmax(-1).cpu().numpy();rank_mean=float(np.mean(ranks)) if ranks else 0
  row=[ix,float(loss.detach()),int(r.sum()),int(((r.sum(-1)>0)&(r.sum(-1)<32)).sum()),int((pred==target).sum()),int((pred==y).sum()),int((g==gtruth).sum()) if g is not None else -1,int((g==gtruth).all(1).sum()) if g is not None else -1,rank_mean,int(sum(q==16 for q in ranks))]
  trace.append(row)
  if u%50==0:
   samples.append(dict(ix=ix,ids=ids.tolist(),f=f.tolist(),true_y=y.tolist(),target=target.tolist(),alternate=alternate.tolist() if alternate is not None else None,
    donor_own=g.tolist() if g is not None else None,donor_truth=gtruth.tolist() if g is not None else None,pred=pred.tolist(),reward_count=r.sum(-1).cpu().tolist()))
  if (u+1)%50==0:print(mode,u+1,np.asarray(trace[-50:])[:,2:].mean(0).round(2).tolist(),'sec',round(time.monotonic()-t0,2),flush=True)
 np.savez_compressed(out/f'{mode}_trace.npz',trace=np.asarray(trace));(out/f'{mode}_samples.json').write_text(json.dumps(samples,separators=(',',':'))+'\n')
 return time.monotonic()-t0
def main():
 p=argparse.ArgumentParser();p.add_argument('--checkpoint',required=True);p.add_argument('--out',required=True,type=Path);p.add_argument('--device',default='cuda');q=p.parse_args()
 q.out.mkdir(parents=True,exist_ok=True);torch.manual_seed(43);torch.set_num_threads(1)
 ck=torch.load(q.checkpoint,weights_only=True,map_location='cpu');m=Model('static-key').to(q.device);d=Model('static-key').to(q.device);d.load_state_dict(ck['model']);d.requires_grad_(False);assert sh(d)==ck['hash']
 meta=dict(device=q.device,torch=torch.__version__,job=os.getenv('SLURM_JOB_ID'),initial_hash=ck['hash'],arms={},start=time.time(),seed=43)
 for mode,steps in [('true_suffix',500),('relabel',500),('direct32',350)]:
  m.load_state_dict(ck['model']);assert sh(m)==ck['hash'];sec=train(m,d,mode,steps,q.device,q.out);assert sh(d)==ck['hash']
  torch.save({'model':m.state_dict(),'hash':sh(m)},q.out/f'{mode}.pt')
  r=run.evaluate(m,q.device,q.out,mode)
  meta['arms'][mode]=dict(seconds=sec,updates=steps,proposals=steps*64*16*32,train_block_forwards=steps*64*(31 if mode=='direct32' else 1),frozen_block_forwards=steps*64*(0 if mode=='direct32' else 62),same_train_block_backward=steps*64*(31 if mode=='direct32' else 1),frozen_donor_decodes=steps*64 if mode!='direct32' else 0)
  (q.out/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
  if mode=='direct32':
   a=json.loads((q.out/'true_suffix_eval.json').read_text())['64-64']['native'];b=json.loads((q.out/'relabel_eval.json').read_text())['64-64']['native'];c=r['64-64']['native'];a32=json.loads((q.out/'true_suffix_eval.json').read_text())['64-32']['native'];b32=json.loads((q.out/'relabel_eval.json').read_text())['64-32']['native'];c32=r['64-32']['native']
   if b['both']>=.8*b['N'] and b['exact']-max(a['exact'],c['exact'])>=.2*b['N'] and b32['exact']>=max(a32['exact'],c32['exact']):
    m.load_state_dict(torch.load(q.out/'relabel.pt',map_location='cpu',weights_only=True)['model']);run.evaluate(m,q.device,q.out,'relabel_large',large=True)
 meta['finish']=time.time();(q.out/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
if __name__=='__main__':main()
