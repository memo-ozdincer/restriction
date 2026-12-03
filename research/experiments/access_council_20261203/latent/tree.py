import argparse,json,time,math,os,hashlib
from pathlib import Path
import numpy as np,torch
from torch.nn import functional as F
from model_source import Model,HEADS,xbits,sh
from fast_decoder import decode as margin_decode
def gen(seed,b,n,L,near=False):
 r=np.random.default_rng(seed);ids=np.stack([r.choice(1024,n,replace=False) for _ in range(b)]);f=np.argsort(r.random((b,L,n)),axis=-1)
 if near:
  for j in range(b):
   for t in range(L):
    a,c=r.choice(n,2,replace=False);f[j,t,a]=f[j,t,c]
 y=scalar_vec(f);x=np.stack([xbits(ids,f[:,t]) for t in range(L)],1)
 return ids,f,y,x
def scalar_vec(f):
 y=np.broadcast_to(np.arange(f.shape[-1]),(len(f),f.shape[-1])).copy()
 for t in range(f.shape[1]):y=np.take_along_axis(f[:,t],y,1)
 return y
def schedule(L,kind,seed=0):
 # returns merge groups sorted by subtree height; operand order always preserved.
 rng=np.random.default_rng(seed);nodes=[];intervals={i:(i,i+1,0) for i in range(L)}
 def visit(a,b):
  if b-a==1:return a
  j=b-1 if kind=='left' else a+1 if kind=='right' else (a+b)//2 if kind=='balanced' else int(rng.integers(a+1,b))
  x=visit(a,j);y=visit(j,b);k=L+len(nodes);d=1+max(intervals[x][2],intervals[y][2]);nodes.append((x,y,k,d));intervals[k]=(a,b,d);return k
 root=visit(0,L);D=intervals[root][2];groups=[[(x,y,k) for x,y,k,d in nodes if d==i] for i in range(1,D+1)];assert sum(map(len,groups))==L-1
 return groups,root,intervals
def merge(m,qh,vh,key):
 block=m.block;B,N,D=qh.shape
 a=block.n1(qh);v=block.n1(vh);ks=block.nk(key)
 def s(x):return x.reshape(B,N,HEADS,D//HEADS).transpose(1,2)
 out=F.scaled_dot_product_attention(s(block.q(a)),s(block.k(ks)),s(block.v(v))).transpose(1,2).reshape(B,N,D);h=qh+block.o(out);return h+block.ff(block.n2(h))
def score_swap(z):
 a=margin_decode(z);r=np.arange(len(a))
 for _ in range(8):
  q=z[:,a].astype(np.float64);d=q[r,r];g=q+q.T-d[:,None]-d[None,:];np.fill_diagonal(g,-np.inf);i,j=np.unravel_index(g.argmax(),g.shape)
  if g[i,j]<=1e-8:break
  a[i],a[j]=a[j],a[i]
 return a
def read(m,h,key):return m.logits(h,key)
def forward(m,x,kind,seed=0,carry='native',trace=False):
 B,L,N,_=x.shape;groups,root,intervals=schedule(L,kind,seed);key=m.key(x[:,0,:,:10]);keybits=x[:,0,:,:10]
 # All primitives encoded at once, no output readout until root.
 e=m.e(x);vals={j:e[:,j] for j in range(L)};raw=[]
 for group in groups:
  G=len(group);q=torch.stack([vals[i] for i,_,_ in group]);v=torch.stack([vals[j] for _,j,_ in group]);k=key[None].expand(G,-1,-1,-1).reshape(G*B,N,-1)
  h=merge(m,q.reshape(G*B,N,-1),v.reshape(G*B,N,-1),k).reshape(G,B,N,-1)
  if carry!='native' or trace:
   z=read(m,h.reshape(G*B,N,-1),k).reshape(G,B,N,N)
   if carry=='swap':p=torch.from_numpy(np.stack([score_swap(zz) for zz in z.detach().cpu().numpy().reshape(-1,N,N)]).reshape(G,B,N)).to(h.device)
   else:p=z.argmax(-1)
   if trace:raw.extend([(node,pp.detach().cpu().numpy()) for (_,_,node),pp in zip(group,p)])
  if carry!='native':
   kb=keybits[None].expand(G,-1,-1,-1);vb=kb.gather(2,p[...,None].expand(-1,-1,-1,10));h=m.e(torch.cat((kb,vb),-1))
  for i,j,node in group:
   vals.pop(i);vals.pop(j)
  for h1,(_,_,node) in zip(h,group):vals[node]=h1
 # Discrete carry final output is the selected root map; don't re-decode from embedding.
 if carry!='native':return z.reshape(B,N,N),p.reshape(B,N),groups,intervals,raw
 z=read(m,vals[root],key);return z,z.argmax(-1),groups,intervals,raw
def train(m,mode,device,out,steps):
 m.train();opt=torch.optim.AdamW(m.parameters(),lr=3e-4);L=32 if mode=='direct32' else 8;kind='left' if mode=='direct32' else mode
 tr=[];raw=[];st=time.monotonic()
 for u in range(steps):
  ix=231000+u;ids,f,y,x=gen(910000+ix,64,16,L);xx=torch.from_numpy(x).to(device);yy=torch.from_numpy(y).to(device)
  z,p,g,intervals,_=forward(m,xx,kind,seed=10000+ix)
  lp=z.log_softmax(-1);pr=lp.detach().exp();uniform=torch.tensor(np.random.default_rng(310000+ix).random((64,16,32)),device=device,dtype=z.dtype)
  acts=torch.searchsorted(pr.cumsum(-1).contiguous(),uniform.contiguous()).clamp_max(15);r=(acts==yy[...,None]).float();a=r-r.mean(-1,keepdim=True)
  loss=-(lp.gather(-1,acts)*a).mean();opt.zero_grad(set_to_none=True);loss.backward();opt.step()
  tr.append([ix,float(loss.detach()),int(r.sum()),int(((r.sum(-1)>0)&(r.sum(-1)<32)).sum()),int((p==yy).sum()),int((p==yy).all(1).sum()),len(g)])
  if u%100==0:raw.append(dict(ix=ix,ids=ids.tolist(),f=f.tolist(),y=y.tolist(),pred=p.detach().cpu().tolist(),schedule=g,depth=len(g),reward_count=r.sum(-1).cpu().tolist()))
  if (u+1)%100==0:print(mode,u+1,np.asarray(tr[-100:])[:,2:].mean(0).round(3).tolist(),'sec',round(time.monotonic()-st,2),flush=True)
 np.savez_compressed(out/f'{mode}_trace.npz',trace=np.asarray(tr));(out/f'{mode}_samples.json').write_text(json.dumps(raw,separators=(',',':'))+'\n');return time.monotonic()-st
def predict(m,a,kind,seed,device,carry='native',chunk=8):
 p=[];ds=[];st=time.monotonic()
 for i in range(0,len(a),chunk):
  x=torch.from_numpy(a[i:i+chunk]).to(device);_,q,g,_,_=forward(m,x,kind,seed,carry);p.append(q.cpu().numpy());ds.append(len(g))
 if device.startswith('cuda'):torch.cuda.synchronize()
 return np.concatenate(p),ds[0],time.monotonic()-st
@torch.no_grad()
def evaluate(m,device,out,mode,large=False):
 m.eval();panels=[(16,8),(16,16),(16,32),(16,64),(64,8),(64,16),(64,32),(64,64)]
 if large:panels=[(64,1024),(256,64)]
 report={};raw={}
 for n,L in panels:
  B=64 if not large else 16;ids,f,y,a=gen(9112000+n*100+L,B,n,L)
  g=f.copy();g[:,-1,:2]=g[:,-1,1::-1];yy=scalar_vec(g);assert (y!=yy).any(1).all()
  aa=np.stack([xbits(ids,g[:,t]) for t in range(L)],1);pref=f'{n}-{L}';r={};joint=np.ones(B,dtype=bool)
  raw.update({pref+'_ids':ids,pref+'_f':f,pref+'_g':g,pref+'_y':y,pref+'_yy':yy})
  for kind,seed in ([('balanced',0),('random',91822),('random',91823)] if large else [('left',0),('balanced',0),('right',0),('random',91822),('random',91823)]):
   name=kind if kind!='random' else f'{kind}{seed}'
   p,d,sec=predict(m,a,kind,seed,device);q,dd,s2=predict(m,aa,kind,seed,device);assert d==dd
   ok=(p==y).all(1);oq=(q==yy).all(1)
   if kind in ('balanced','random'):joint&=ok&oq
   r[name]=dict(exact=int(ok.sum()),changed=int(oq.sum()),both=int((ok&oq).sum()),nodes=int((p==y).sum()),N=B,depth=d,seconds=sec+s2,merges=2*B*(L-1))
   raw[pref+'_'+name+'_pred']=p;raw[pref+'_'+name+'_changed']=q
  for kind,seed in [('balanced',0),('random',91822)]:
   for carry in ('greedy','swap'):
    name=f'{kind}_{carry}';p,d,sec=predict(m,a,kind,seed,device,carry);q,dd,s2=predict(m,aa,kind,seed,device,carry)
    ok=(p==y).all(1);oq=(q==yy).all(1);r[name]=dict(exact=int(ok.sum()),changed=int(oq.sum()),both=int((ok&oq).sum()),nodes=int((p==y).sum()),N=B,depth=d,seconds=sec+s2,merges=2*B*(L-1),decode_calls=2*B*(L-1));raw[pref+'_'+name+'_pred']=p;raw[pref+'_'+name+'_changed']=q
  r['joint_bal_random']=int(joint.sum());report[pref]=r;print(mode,pref,{k:v['both'] if isinstance(v,dict) else v for k,v in r.items()},flush=True)
 np.savez_compressed(out/f'{mode}_eval.npz',**raw);(out/f'{mode}_eval.json').write_text(json.dumps(report,indent=2)+'\n');return report
def main():
 a=argparse.ArgumentParser();a.add_argument('--checkpoint',required=True);a.add_argument('--out',type=Path,required=True);a.add_argument('--device',default='cuda');q=a.parse_args();q.out.mkdir(parents=True,exist_ok=True)
 torch.manual_seed(43);torch.set_num_threads(1);ck=torch.load(q.checkpoint,map_location='cpu',weights_only=True);m=Model('static-key').to(q.device);m.load_state_dict(ck['model']);assert sh(m)==ck['hash']
 meta=dict(initial_hash=ck['hash'],seed=43,job=os.getenv('SLURM_JOB_ID'),torch=torch.__version__,device=q.device,start=time.time(),arms={})
 evaluate(m,q.device,q.out,'frozen')
 for mode,steps in [('left',2000),('balanced',2000),('random',2000),('direct32',451)]:
  m.load_state_dict(ck['model']);assert sh(m)==ck['hash'];sec=train(m,mode,q.device,q.out,steps);torch.save({'model':m.state_dict(),'hash':sh(m)},q.out/f'{mode}.pt')
  r=evaluate(m,q.device,q.out,mode);L=32 if mode=='direct32' else 8
  meta['arms'][mode]=dict(seconds=sec,steps=steps,proposals=steps*64*16*32,merges=steps*64*(L-1),backwards=steps*64*(L-1))
  (q.out/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
  if mode=='direct32':
   rr=json.load(open(q.out/'random_eval.json'));a=rr['64-64']['joint_bal_random'];b=json.load(open(q.out/'balanced_eval.json'))['64-64']['joint_bal_random'];c=json.load(open(q.out/'left_eval.json'))['64-64']['joint_bal_random'];d=r['64-64']['joint_bal_random']
   if a>=52 and a-max(b,c,d)>=13 and rr['16-8']['joint_bal_random']>=58:
    m.load_state_dict(torch.load(q.out/'random.pt',weights_only=True,map_location='cpu')['model']);evaluate(m,q.device,q.out,'large',large=True)
 meta['finish']=time.time();(q.out/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
if __name__=='__main__':main()
