from pathlib import Path
import importlib.util,sys,json,hashlib,time,os
import numpy as np
ROOT=Path(__file__).resolve().parent; EXP=ROOT.parents[1]; A=EXP/'noise_addition_selected'; F=EXP/'noise_full_adder_mechanism'
# Load archived bank specification verbatim, without changing source files.
sys.path.insert(0,str(A));import base
import frozen_long_width as long
spec=importlib.util.spec_from_file_location('mechanism',F/'run.py');mech=importlib.util.module_from_spec(spec);spec.loader.exec_module(mech)

def bits(a):return ''.join(str(int(v)) for v in a)
def decode(w,h):return base.sigmoid(np.concatenate([h[:,1:]@w['sum']+w['sum_b'][0],(h[:,-1]@w['carry']+w['carry_b'][0])[:,None]],1))
def trace_mech(w,record,kind):
 x=mech.make_bank(kind);y,inc,lag,typ=mech.label(x);assert hashlib.sha256(x.tobytes()+y.tobytes()).hexdigest()==record['bank_sha256']; N=mech.N;h=np.zeros((len(x),mech.WIDTH+1,len(w['sum'])),'f');bx=x@w['obs']+w['bias'];near=np.zeros_like(h);allrows=[dict(i=i,operand_a=bits(x[i,1:,0]),operand_b=bits(x[i,1:,1]),partner_a=bits(x[i+N,1:,0]),partner_b=bits(x[i+N,1:,1]),carry=[int(x[i,0,3]),int(x[i+N,0,3])],truth=[bits(y[i]),bits(y[i+N])],ticks={}) for i in range(N)]
 for t in range(1,mech.T+1):
  near[:,1:]=h[:,:-1];h=np.tanh(h@w['self']+near@w['near']+bx)
  if str(t) in record['record']:
   p=decode(w,h);pred=(p>.5);correct=pred==y;paircorrect=correct[:N]&correct[N:]
   z=record['record'][str(t)];assert int(correct.all(1).sum())==z['greedy_words'];assert int((correct[:N].all(1)&correct[N:].all(1)).sum())==z['both_words'];assert np.array_equal(paircorrect.mean(0),np.array(z['both_pair_correct']))
   hd=np.linalg.norm(h[:N]-h[N:],axis=-1)
   carry=np.where(base.sigmoid(h@w['carry']+w['carry_b'][0])>.5,1,0) # off-terminal diagnostic only
   for i,row in enumerate(allrows):
    row['ticks'][str(t)]=dict(pred=[bits(pred[i]),bits(pred[i+N])],native_carry_readout_applied_at_all_cells=[bits(carry[i]),bits(carry[i+N])],hidden_delta=hd[i].tolist(),wrong=[np.flatnonzero(~correct[i]).tolist(),np.flatnonzero(~correct[i+N]).tolist()],false_dependence=np.flatnonzero((pred[i]!=pred[i+N])&(y[i]==y[i+N])).tolist(),missed_dependence=np.flatnonzero((pred[i]==pred[i+N])&(y[i]!=y[i+N])).tolist())
 return dict(kind=kind,rows=allrows)

def trace_long(w,record):
 width=256;banks=[long.make_bank(width,k,n,98000+width+1000*j) for j,(k,n) in enumerate(long.SPECS)];x=np.concatenate([b[0] for b in banks],0);y=np.concatenate([b[1] for b in banks],0);rows=[dict(i=i,kind='random' if i<64 else 'balanced' if i<128 else 'propagate',a=bits(x[i,1:,0]),b=bits(x[i,1:,1]),cin=int(x[i,0,3]),truth=bits(y[i]),ticks={}) for i in range(len(x))];h=np.zeros((len(x),width+1,len(w['sum'])),'f');bx=x@w['obs']+w['bias'];near=np.zeros_like(h);ticks=(6,16,32,64,128,256,512,1024)
 for t in range(1,max(ticks)+1):
  near[:,1:]=h[:,:-1];h=np.tanh(h@w['self']+near@w['near']+bx)
  if t in ticks:
   p=decode(w,h);pred=p>.5
   for i,row in enumerate(rows):row['ticks'][str(t)]=dict(pred=bits(pred[i]),wrong=np.flatnonzero(pred[i]!=y[i]).tolist())
   if str(t) in record['eval']:
    off=0
    for (k,n),(xx,yy,ss,u,sha) in zip(long.SPECS,banks):
     z=long.score(p[off:off+n],xx,yy,ss,u);ref=record['eval'][str(t)][k];assert ref['bank_sha256']==sha;assert ref['greedy']==z['greedy'];assert ref['sampled']==z['sampled'];off+=n
 return rows

if __name__=='__main__':
 import gzip
 st=time.monotonic();arc={r['policy']:r for r in json.loads((F/'results.json').read_text())};L={(r['policy'],r['width']):r for r in json.loads((A/'frozen_long_width.json').read_text())['rows']};ans=[]
 for n in ('fixed-0','noise30-0'):
  f=A/'results'/f'{n}.json';sha=hashlib.sha256(f.read_bytes()).hexdigest();assert sha==arc[n]['source_sha256']==L[n,256]['source_sha256'];w={k:np.array(v,'f') for k,v in json.loads(f.read_text())['weights'].items()};out=dict(policy=n,sha=sha,banks=[trace_mech(w,arc[n]['banks'][k],k) for k in ('generated','overridden')]);out['long']=trace_long(w,L[n,256]);ans.append(out);print(n,'complete',flush=True)
 with gzip.open(ROOT/'addition_nodes.json.gz','wt') as f:json.dump(dict(data=ans,wall_s=time.monotonic()-st,source_hashes={str(p.relative_to(EXP)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [Path(mech.__file__),Path(long.__file__),Path(base.__file__)]}),f,separators=(',',':'))
