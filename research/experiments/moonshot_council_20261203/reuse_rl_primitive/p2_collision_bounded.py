import json,time,math,torch,numpy as np,hashlib
from pathlib import Path
import run as r
from fast_decoder import decode
old=r.r;HERE=Path(__file__).resolve().parent
torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
# Exact existing score-exchange rule from ../reuse_collision_pilot/swap.py; no labels.
def swap(z,a,maxswap=8):
 a=a.copy();n=len(a);r=np.arange(n);moves=[];work=0
 for _ in range(maxswap):
  q=z[:,a].astype(np.float64);dia=q[r,r];gain=q+q.T-dia[:,None]-dia[None,:];np.fill_diagonal(gain,-np.inf);work+=n*n
  i,j=np.unravel_index(gain.argmax(),gain.shape);v=float(gain[i,j])
  if v<=1e-8:break
  old=float(z[r,a].astype(np.float64).sum());a[i],a[j]=a[j],a[i];new=float(z[r,a].astype(np.float64).sum());assert abs(new-old-v)<1e-6
  moves.append([int(i),int(j),v])
 return a,moves,work
def oracle(f,p):
 y=np.tile(np.arange(f.shape[1]),(len(f),1))
 for _ in range(p):y=np.take_along_axis(f,y,axis=1)
 assert np.array_equal(y,old.powjump(f,p));return y
@torch.no_grad()
def predict(m,ids,f,p,mode):
 n=f.shape[1];bs=min(16,4096//n);T=int(math.log2(p));tr=[];rows=[];swaps=[];work=0;start=time.perf_counter()
 for j in range(0,len(f),bs):
  I=ids[j:j+bs];g=f[j:j+len(I)].copy();st=[g.copy()];rc=[];sc=[]
  for _ in range(T):
   z=m(torch.from_numpy(old.xbits(I,g)),1).numpy();gg=z.argmax(-1);res=[];nm=[]
   for a in gg:
    c=np.bincount(a,minlength=n);res.append(int((c[a]!=1).sum()))
   if mode!='greedy':
    gg=np.asarray([decode(s) for s in z])
   if mode=='swap':
    out=[]
    for q,a in zip(z,gg):
     b,mv,w=swap(q,a);out.append(b);nm.append(len(mv));work+=w
    gg=np.asarray(out)
   else:nm=[0]*len(gg)
   g=gg;st.append(g.copy());rc.append(res);sc.append(nm)
  tr.append(np.stack(st,1));rows.append(np.stack(rc,1));swaps.append(np.stack(sc,1))
 return np.concatenate(tr),np.concatenate(rows),np.concatenate(swaps),work,time.perf_counter()-start
def met(tr,f,p):
 out=[]
 for t in range(tr.shape[1]):
  y=oracle(f,2**t);ok=tr[:,t]==y;out.append(dict(power=2**t,n=len(y),whole=int(ok.all(1).sum()),nodes=int(ok.sum()),total_nodes=int(ok.size)))
 return out
m=old.Model('static-key');m.load_state_dict(torch.load(HERE/'p2-only-42/final.pt',weights_only=True)['model']);m.eval();assert old.sh(m)==json.loads((HERE/'p2-only-42/report.json').read_text())['model_sha'];orig=np.load(HERE/'p2-only-42/scale.npz');res={};raw={}
for mode in ('greedy','margin','swap'):
 ev={}
 def one(n,p,N):
  for kind in ('cycle','random'):
   # Existing p16/p32 cycle from p2-only report retained, others fixed predeclared.
   seed=681913+p if n==64 and kind=='cycle' and p in (16,32) else 682001+100*n+p+1000*(kind=='random')
   ids,f,y=old.bank(n,p,kind,N,seed);tr,rr,ss,w,t=predict(m,ids,f,p,mode)
   if mode=='greedy' and n==64 and kind=='cycle' and p in (16,32):assert np.array_equal(tr[:,-1],orig[f'64-{p}-cycle_g'])
   key=f'{n}-{p}-{kind}';ev[key]=dict(stages=met(tr,f,p),block_ticks=N*n*int(math.log2(p)),attention_pairs=N*n*n*int(math.log2(p)),readout_pairs=N*n*n*int(math.log2(p)),collision_rows_mean=float(rr.mean()),swaps=int(ss.sum()),swap_score_entries=w,wall_s=t)
   for k,v in [('ids',ids),('f',f),('y',y),('tr',tr),('residual_rows',rr),('swaps',ss)]:raw[mode+'_'+key+'_'+k]=v
  ids,f,g,y,yy=old.cfb(n,p,N,683001+100*n+p);a,rr,ss,w,t=predict(m,ids,f,p,mode);b,rr2,ss2,w2,t2=predict(m,ids,g,p,mode);aa=(a[:,-1]==y).all(1);bb=(b[:,-1]==yy).all(1);key=f'{n}-{p}-cf';ev[key]=dict(n=len(y),both=int((aa&bb).sum()),first=int(aa.sum()),second=int(bb.sum()),swap_score_entries=w+w2,wall_s=t+t2)
  for k,v in [('ids',ids),('f',f),('g',g),('y',y),('yy',yy),('a',a),('b',b),('residual_rows_a',rr),('residual_rows_b',rr2),('swaps_a',ss),('swaps_b',ss2)]:raw[mode+'_'+key+'_'+k]=v
  print(mode,n,p,[(k,v['stages'][-1]['whole'] if 'stages'in v else v['both']) for k,v in ev.items() if k.startswith(f'{n}-{p}-')],flush=True)
 for p in (2,16,32):one(64,p,128)
 gate=all(ev[f'64-32-{kind}']['stages'][-1]['whole']>=.95*128 for kind in ('cycle','random')) and ev['64-32-cf']['both']>=.95*ev['64-32-cf']['n']
 if gate:
  one(256,128,16)
  gate256=all(ev[f'256-128-{kind}']['stages'][-1]['whole']>=.95*16 for kind in ('cycle','random')) and ev['256-128-cf']['both']>=.95*ev['256-128-cf']['n']
  if gate256:one(1024,256,16)
 res[mode]=dict(gate=gate,banks=ev,source_swap_sha=hashlib.sha256((HERE.parent/'reuse_collision_pilot/swap.py').read_bytes()).hexdigest())
 (HERE/'p2_collision.json').write_text(json.dumps(res,indent=2)+'\n');np.savez_compressed(HERE/'p2_collision_raw.npz',**raw)
