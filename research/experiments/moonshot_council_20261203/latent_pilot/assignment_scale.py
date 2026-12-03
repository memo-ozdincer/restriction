import json,time,subprocess,struct,torch,numpy as np
from pathlib import Path
import run as r
HERE=Path(__file__).resolve().parent
torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
N=1024;B=16;T=8
proc=subprocess.Popen(['/opt/homebrew/bin/python3',str(HERE/'assignment_worker.py')],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
version=proc.stdout.readline().decode().strip();assert version
def solve(logits,truth=None):
 proc.stdin.write(logits.astype('<f4').tobytes());proc.stdin.flush();buf=proc.stdout.read(N*4+8);assert len(buf)==N*4+8
 a=np.frombuffer(buf[:N*4],dtype='<i4').copy();assert len(np.unique(a))==N
 q=float(logits[np.arange(N),a].astype(np.float64).sum());g=float(logits.max(-1).astype(np.float64).sum());assert q<=g+1e-5
 if truth is not None:
  t=float(logits[np.arange(N),truth].astype(np.float64).sum());assert q+1e-5>=t
 return a,struct.unpack('<d',buf[N*4:])[0]
def cycle_power(f,p):
 o=np.empty_like(f);vis=np.zeros(len(f),bool)
 for j in range(len(f)):
  if vis[j]:continue
  cyc=[];a=j
  while not vis[a]:vis[a]=1;cyc.append(a);a=int(f[a])
  assert a==j
  for i,a in enumerate(cyc):o[a]=cyc[(i+p)%len(cyc)]
 return o
def metrics(a,y):
 ok=a==y;return dict(whole=int(ok.all(1).sum()),nodes=int(ok.sum()),total_nodes=int(ok.size))
results={};raw={}
for name in ('static-key-42','static-key-43','dynamic-key-42'):
 folder=HERE/name;z=np.load(folder/'refresh_scale.npz');m=r.Model(name.rsplit('-',1)[0]);m.load_state_dict(torch.load(folder/'final.pt',weights_only=True)['model']);m.eval();parts={}
 for kind in ('cycle','rewired','random'):
  pref='1024-256-'+kind+'_';ids=z[pref+'ids'][:B];f=z[pref+'f'][:B];y=z[pref+'y'][:B];truth=np.stack([np.asarray([cycle_power(row,2**t) for row in f]) for t in range(T+1)],1);assert np.array_equal(y,truth[:,-1]) and np.array_equal(y,r.powseq(f,256))
  native=[];refresh=[];native_ft=0.;refresh_ft=0.;native_st=0.;refresh_st=0.
  with torch.no_grad():
   for i in range(B):
    x=torch.from_numpy(r.xbits(ids[i:i+1],f[i:i+1]));start=time.perf_counter();logits=m(x,T).numpy()[0];native_ft+=time.perf_counter()-start;a,st=solve(logits,y[i]);native_st+=st;native.append(a)
    assert np.array_equal(logits.argmax(-1),z[pref+'native'][i])
    start=time.perf_counter();logits=m(x,0).numpy()[0];refresh_ft+=time.perf_counter()-start;g,st=solve(logits,truth[i,0]);refresh_st+=st;ts=[g.copy()]
    for t in range(1,T+1):
     # Model's actual assigned previous map only, no oracle.
     xx=torch.from_numpy(r.xbits(ids[i:i+1],g[None]));start=time.perf_counter();logits=m(xx,1).numpy()[0];refresh_ft+=time.perf_counter()-start;g,st=solve(logits,truth[i,t]);refresh_st+=st;ts.append(g.copy())
    refresh.append(ts)
  a=np.asarray(native);q=np.asarray(refresh);assert q.shape==(B,T+1,N)
  ng=z[pref+'native'][:B];gr=z[pref+'refreshed'][:B];p1=z[pref+'decoded'][:B];hybrid=r.powjump(q[:,0],256);assert np.array_equal(hybrid,r.powseq(q[:,0],256));hybg=r.powjump(p1,256);assert np.array_equal(hybg,z[pref+'learned_seq'][:B])
  key=name+'_'+kind;raw[key+'_ids']=ids;raw[key+'_f']=f;raw[key+'_truth_all']=truth;raw[key+'_native_greedy']=ng;raw[key+'_native_assignment']=a;raw[key+'_greedy_refresh']=gr;raw[key+'_assignment_refresh_all']=q;raw[key+'_hybrid_assignment_p1']=hybrid;raw[key+'_hybrid_greedy_p1']=hybg
  parts[kind]=dict(n=B,native_greedy=metrics(ng,y),native_assignment=metrics(a,y),greedy_refresh=metrics(gr,y),assignment_refresh=metrics(q[:,-1],y),assignment_refresh_stages={str(2**t):metrics(q[:,t],truth[:,t]) for t in range(T+1)},hybrid_assignment_p1=metrics(hybrid,y),hybrid_greedy_p1=metrics(hybg,y),native_forward_wall_s=native_ft,assignment_refresh_forward_wall_s=refresh_ft,native_solver_wall_s=native_st,refresh_solver_wall_s=refresh_st,
    counts=dict(native_and_refresh_block_ticks=B*N*T,native_and_refresh_attention_pair_ticks=B*N*N*T,native_encoder_node_ticks=B*N,refresh_encoder_node_ticks=B*N*(T+1),native_readout_pair_ticks=B*N*N,refresh_readout_pair_ticks=B*N*N*(T+1),native_assignment_maps=B,refresh_assignment_maps=B*(T+1),native_assignment_score_entries=B*N*N,refresh_assignment_score_entries=B*N*N*(T+1)))
  print(name,kind,'native-assignment',parts[kind]['native_assignment']['whole'],'refresh-assign',parts[kind]['assignment_refresh']['whole'],'stage whole',[parts[kind]['assignment_refresh_stages'][str(2**t)]['whole'] for t in range(T+1)],'solver s',round(refresh_st,2),flush=True)
 results[name]=parts
 # Save incrementally after each seed, raw score matrices deliberately not retained.
 (HERE/'assignment_scale.json').write_text(json.dumps(dict(scipy=version,models=results),indent=2)+'\n');np.savez_compressed(HERE/'assignment_scale_raw.npz',**raw)
proc.stdin.close();assert proc.wait()==0
