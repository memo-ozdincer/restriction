from pathlib import Path
import sys,json,hashlib,time,gzip,itertools,os
import numpy as np
ROOT=Path(__file__).resolve().parent;E=ROOT.parents[1];M=E/'noise_mixed_operator_transfer';sys.path.insert(0,str(M));import run as orig
c=orig.tr.tree(depth=2);x,y=orig.enum(c,mixed=True);gate=np.flatnonzero(c[:,0]>=0);lf=np.flatnonzero(c[:,0]<0);left,right=c[0];tags=x[:,gate,3:].argmax(-1);leaves=x[:,lf,:3].argmax(-1);hash0=hashlib.sha256(c.tobytes()+x.tobytes()+y.tobytes()).hexdigest()
keys={(tuple(t),tuple(l)):i for i,(t,l) in enumerate(zip(tags,leaves))};pairs=[]
for i,(t,l) in enumerate(zip(tags,leaves)):
 for n in (1,2):
  t2=t.copy();t2[n]=1-t2[n];j=keys.get((tuple(t2),tuple(l)))
  if j is not None and i<j and np.array_equal(y[i],y[j]):pairs.append((i,j,n))

def decode(w,h):
 z=h@w['out']+w['ob'];p=np.exp(z-z.max(-1,keepdims=True));return (p/p.sum(-1,keepdims=True)).argmax(-1)
def clamp(w,states,tag):
 h=np.zeros((len(states),len(w['bias'])),'f');bx=np.eye(5,dtype='f')[np.asarray(tag)+3]@w['obs']+w['bias'];nb=states.sum(1);out=[]
 for t in range(30):
  h=np.tanh(h@w['self']+nb@w['left']+bx);out.append(decode(w,h).tolist())
 return np.array(out)
def run(f):
 d=json.loads(f.read_text());w={k:np.array(v,'f') for k,v in d['weights'].items()};q=d['eval']['mixed-d2-enum'];assert q['bank_sha256']==hash0
 histories=[];states6=[];states30=[]
 for s in range(0,len(x),32):
  xx=x[s:s+32];h=np.zeros((len(xx),len(c),len(w['bias'])),'f');bx=xx@w['obs']+w['bias'];out=[]
  for t in range(1,31):
   nb=np.zeros_like(h);a,b=c[gate].T;nb[:,gate]=h[:,a]+h[:,b];h=np.tanh(h@w['self']+nb@w['left']+bx);out.append(decode(w,h))
   if t==6:states6.append(h.copy())
   if t==30:states30.append(h.copy())
  histories.append(np.array(out))
 pred=np.concatenate(histories,axis=1);H6=np.concatenate(states6);H30=np.concatenate(states30);r=pred[5]==y
 assert int(r[:,0].sum())==q['greedy'] and int(r[:,gate].sum())==q['gate_correct'] and int(r[:,gate].all(1).sum())==q['all_gates']
 cl={6:clamp(w,H6[:,[left,right]],tags[:,0]),30:clamp(w,H30[:,[left,right]],tags[:,0])}
 findings=[];counts={}
 for t in (6,30):
  z=pred[t-1];idx=0
  for i,j,n in pairs:
   if not (z[i,[left,right]]==y[i,[left,right]]).all() or not (z[j,[left,right]]==y[j,[left,right]]).all():continue
   idx+=1
   if (z[i,0]==y[i,0]) == (z[j,0]==y[j,0]):continue
   state=H6 if t==6 else H30
   findings.append(dict(t=t,i=i,j=j,flipped_node=int(gate[n]),leaves=leaves[i].tolist(),tags=[tags[i].tolist(),tags[j].tolist()],truth=y[i].tolist(),trace=[pred[:,i].tolist(),pred[:,j].tolist()],hidden_delta=np.linalg.norm(state[i]-state[j],axis=-1).tolist(),clamped_child_vectors=np.array([state[i,[left,right]],state[j,[left,right]]]).tolist(),clamp_trace=[cl[t][:,i].tolist(),cl[t][:,j].tolist()],root_clamp_still_diff=bool((cl[t][-1,i]==y[i,0])!=(cl[t][-1,j]==y[j,0]))))
  z1=[f for f in findings if f['t']==t];counts[t]=dict(root_correct=int((z[:,0]==y[:,0]).sum()),eligible_pairs=idx,outcome_diff=len(z1),clamp_outcome_diff=sum(f['root_clamp_still_diff'] for f in z1))
 return dict(file=f.name,qualified=d['qualified'],weights_sha256=hashlib.sha256(f.read_bytes()).hexdigest(),counts=counts,findings=findings)
if __name__=='__main__':
 st=time.monotonic();out=[]
 for mode in ('fixed','noise30'):
  for nm in (f'p1-172-{mode}.json',f'p2-hom-172-{mode}.json',f'p2-mix-172-{mode}.json'):
   r=run(M/'results'/nm);out.append(r);print(r['file'],r['counts'],flush=True)
 with gzip.open(ROOT/'mixed_nodes.json.gz','wt') as f:json.dump(dict(bank_hash=hash0,graph=c.tolist(),pair_count=len(pairs),data=out,wall_s=time.monotonic()-st,source_hash=hashlib.sha256(Path(orig.__file__).read_bytes()).hexdigest()),f,separators=(',',':'))
