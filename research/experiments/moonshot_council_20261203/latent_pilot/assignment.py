import json,time,subprocess,struct,torch,numpy as np
from pathlib import Path
import run as r
HERE=Path(__file__).resolve().parent
torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
N=1024;B=16
proc=subprocess.Popen(['/opt/homebrew/bin/python3',str(HERE/'assignment_worker.py')],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
version=proc.stdout.readline().decode().strip();assert version
def solve(logits):
 proc.stdin.write(logits.astype('<f4').tobytes());proc.stdin.flush();buf=proc.stdout.read(N*4+8);assert len(buf)==N*4+8
 return np.frombuffer(buf[:N*4],dtype='<i4').copy(),struct.unpack('<d',buf[N*4:])[0]
def ycycle(f):
 # second reference explicit scalar, exact indices.
 return np.asarray([[int(row[int(row[i])]) for i in range(len(row))] for row in f],dtype=np.int64)
result={};raw={}
for name in ('static-key-42','static-key-43','dynamic-key-42'):
 folder=HERE/name;z=np.load(folder/'refresh_scale.npz')
 m=r.Model(name.rsplit('-',1)[0]);m.load_state_dict(torch.load(folder/'final.pt',weights_only=True)['model']);m.eval();modelout={}
 for kind in ('cycle','rewired','random'):
  pref='1024-256-'+kind+'_';ids=z[pref+'ids'][:B];f=z[pref+'f'][:B];truth=ycycle(f)
  assert np.array_equal(truth,r.powseq(f,2)) and np.array_equal(truth,r.powjump(f,2))
  greedy=[];assign=[];scores=[];rt=0.;st=0.;allmargins=[]
  with torch.no_grad():
   for i in range(B):
    start=time.perf_counter();logits=m(torch.from_numpy(r.xbits(ids[i:i+1],f[i:i+1])),1).numpy()[0];rt+=time.perf_counter()-start
    a=logits.argmax(-1);b,t=solve(logits);st+=t;assert len(np.unique(b))==N
    gscore=float(logits[np.arange(N),a].astype(np.float64).sum());ascore=float(logits[np.arange(N),b].astype(np.float64).sum());yscore=float(logits[np.arange(N),truth[i]].astype(np.float64).sum())
    assert gscore+1e-5>=ascore and ascore+1e-5>=yscore
    greedy.append(a);assign.append(b);scores.append([gscore,ascore,yscore])
    # Values for independent retrospective diagnosis, no scores supplied to solver beyond raw logits.
    allmargins.append(np.stack([logits[np.arange(N),a],logits[np.arange(N),b],logits[np.arange(N),truth[i]]],1))
  a,b=np.asarray(greedy),np.asarray(assign);ga=a==truth;gb=b==truth
  # Native logits were computed using original record map; must equal archived first native call on overlapping first8 banks.
  assert np.array_equal(a[:8],z[pref+'native_trace'][:,1])
  modelout[kind]=dict(n=B,num_nodes=B*N,greedy_whole=int(ga.all(1).sum()),assignment_whole=int(gb.all(1).sum()),greedy_correct_nodes=int(ga.sum()),assignment_correct_nodes=int(gb.sum()),greedy_nonpermutation=int(sum(len(np.unique(j))!=N for j in a)),assignment_nonpermutation=0,rescued_whole=int((gb.all(1)&~ga.all(1)).sum()),harmed_whole=int((ga.all(1)&~gb.all(1)).sum()),rescued_nodes=int((gb&~ga).sum()),harmed_nodes=int((ga&~gb).sum()),assignment_changes=int((a!=b).sum()),forward_wall_s=rt,solve_wall_s=st,score_entries=B*N*N,greedy_scores=[x[0] for x in scores],assignment_scores=[x[1] for x in scores],truth_scores=[x[2] for x in scores])
  key=name+'_'+kind;raw[key+'_ids']=ids;raw[key+'_f']=f;raw[key+'_truth']=truth;raw[key+'_greedy']=a;raw[key+'_assignment']=b;raw[key+'_chosen_score_rows']=np.asarray(allmargins)
  print(name,kind,'greedy',int(ga.all(1).sum()),'assignment',int(gb.all(1).sum()),'wrong nodes',int((~ga).sum()),'→',int((~gb).sum()),'solver_s',round(st,2),flush=True)
 result[name]=modelout
proc.stdin.close();assert proc.wait()==0
(HERE/'assignment.json').write_text(json.dumps(dict(scipy=version,model_results=result),indent=2)+'\n');np.savez_compressed(HERE/'assignment_raw.npz',**raw)
