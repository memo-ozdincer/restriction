"""Independently verify every permutation label and metric using cycle decomposition."""
import json,hashlib
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
def cycles(f,p):
 n=len(f);o=np.empty(n,dtype=np.int64);vis=np.zeros(n,bool)
 for j in range(n):
  if vis[j]:continue
  cyc=[];i=j
  while not vis[i]:vis[i]=True;cyc.append(i);i=int(f[i])
  assert i==j
  for k,i in enumerate(cyc):o[i]=cyc[(k+p)%len(cyc)]
 return o
def independent(f,p):
 return np.asarray([cycles(row,p) for row in f])
def generic_power(f,p):
 result=np.tile(np.arange(f.shape[1]),(len(f),1));g=f.copy()
 for _ in range(p.bit_length()):
  if p%2:result=np.asarray([g[i,row] for i,row in enumerate(result)])
  p//=2;g=np.asarray([row[row] for row in g])
 return result
out={};bankhash={}
for name in ('static-key-42','static-key-43','dynamic-key-42'):
 d=HERE/name;z=np.load(d/'refresh_scale.npz');reports=json.loads((d/'refresh_scale.json').read_text());rr={}
 for key,parts in reports.items():
  n,p=map(int,key.split('-'));ybank={}
  for kind in ('cycle','rewired','random'):
   pref=key+'-'+kind+'_';ids,f,y=[z[pref+x] for x in ('ids','f','y')]
   h=hashlib.sha256(ids.tobytes()+f.tobytes()+y.tobytes()).hexdigest()
   if pref in bankhash:assert bankhash[pref]==h
   bankhash[pref]=h
   assert np.array_equal(independent(f,p),y),(name,key,kind)
   scores={}
   for rk,metric,ref in [('native','native',y),('refreshed','refreshed',y),('decoded','decoded_input',f),('learned_seq','learned_input_classical_sequential',y)]:
    pred=z[pref+rk];ok=pred==ref;a=int(ok.all(1).sum());b=int(ok.sum());assert a==parts[kind][metric]['whole'] and b==parts[kind][metric]['nodes']
    assert (pred>=0).all() and (pred<n).all()
    scores[rk]=[a,b]
    if rk in ('native','refreshed'):
     trace=z[pref+('native_trace' if rk=='native' else 'refresh_trace')]
     assert np.array_equal(trace[:,-1],pred[:len(trace)])
   hybrid=generic_power(z[pref+'decoded'],p);assert np.array_equal(hybrid,z[pref+'learned_seq'])
   ybank[kind]=y
   rr[key+'-'+kind]=dict(all_labels_verified=int(y.size),scores=scores,bank_sha=h)
  for k in ('native','refreshed','learned_seq'):
   a=z[key+'-cycle_'+k];b=z[key+'-rewired_'+k];count=int(((a==ybank['cycle']).all(1)&(b==ybank['rewired']).all(1)).sum());assert count==parts['paired_both_exact'][k]
 out[name]=rr
(HERE/'verify_scale.json').write_text(json.dumps(out,indent=2)+'\n');print('all',len(bankhash),'fresh banks checked across',len(out),'endpoints')
