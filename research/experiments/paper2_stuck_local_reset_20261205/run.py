import sys,json,time,hashlib
from pathlib import Path
import numpy as np,torch
P=Path(__file__).resolve().parent;E=P.parent
sys.path.insert(0,str(E/'paper2_deep_thinking_w2_20261203'))
from vendor.dt_net_1d import dt_net_recall_1d
torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
cp=E/'paper2_progressive_native_invariants_20261203/progressive.pth';n=dt_net_recall_1d(64).eval();n.load_state_dict(torch.load(cp,map_location='cpu',weights_only=True),strict=True)
d=np.load(E/'frontier_dt_premise_change_20261203/results/progressive/raw.npz');i=int(np.flatnonzero(d['w128_ids']==2876)[0]);bits=d['w128_input_bits'][i];x=torch.tensor(bits*2.-1.,dtype=torch.float32)[None,None];xp=x.clone();xp[:,:,64]*=-1
target=lambda x:torch.from_numpy(np.bitwise_xor.accumulate((x[:,0].numpy()>0).astype(np.int64),axis=1))
y=target(x);yp=target(xp)
def recur(x,h):return n.recur_block(torch.cat((h,x),1))
def run(x,h,T,y):
 er=[];states=[];res=[]
 for t in range(T+1):
  er.append((n.head(h).argmax(1)!=y).numpy()[0]);states.append(h.numpy()[0].copy())
  h2=recur(x,h);res.append(float((h2-h).abs().max()));h=h2
 return np.array(er),np.array(states),np.array(res)
def persistent(e):return int(np.flatnonzero(e.any(1))[-1]+1) if e.any() and not e[-1].any() else (0 if not e.any() else len(e))
def main():
 t=time.perf_counter();raw={};rows=[]
 with torch.inference_mode():
  orig,states,res=run(x,n.projection(x),128,y);cold,_,_=run(xp,n.projection(xp),128,yp);assert not orig[64:].any() and persistent(cold)==38
  for age in (64,128):
   h=torch.tensor(states[age])[None];proj=n.projection(xp);rng=torch.Generator().manual_seed(3232+age)
   def record(label,z,w=0):
    e,s,r=run(xp,z,128,yp);raw[f'a{age}_{label}_errors']=e;raw[f'a{age}_{label}_residual']=r
    rows.append(dict(age=age,arm=label,width=w,first_persistent=persistent(e),final_errors=int(e[-1].sum()),prefix_errors=int(e[:,:64].sum()),initial_residual=float(r[0]),last_residual=float(r[-1])))
   record('raw',h);assert np.all(raw[f'a{age}_raw_errors'][:,64:]) and not raw[f'a{age}_raw_errors'][:,:64].any()
   record('full',proj,128)
   z=h.clone();z[:,:,64:]=proj[:,:,64:];record('suffix',z,64)
   for w in (1,3,7,15,31,63):
    a=64-w//2;b=a+w;z=h.clone();z[:,:,a:b]=proj[:,:,a:b];record(f'local_{w}',z,w)
    q=h.clone();q[:,:,a:b]=torch.tensor(states[16])[None,:,a:b];record(f'early_{w}',q,w)
    shift=max(0,32-w//2);end=shift+w;q=h.clone();q[:,:,shift:end]=proj[:,:,shift:end];record(f'prefix_{w}',q,w)
    q=h.clone();noise=torch.randn((1,64,w),generator=rng);delta=z[:,:,a:b]-h[:,:,a:b];q[:,:,a:b]+=noise*(delta.norm()/noise.norm());record(f'noise_{w}',q,w)
  print(json.dumps(rows,indent=2));np.savez_compressed(P/'raw.npz',**raw)
 (P/'results.json').write_text(json.dumps(dict(rows=rows,wall=time.perf_counter()-t,cp_sha=hashlib.sha256(cp.read_bytes()).hexdigest(),torch=torch.__version__),indent=2))
if __name__=='__main__':main()
