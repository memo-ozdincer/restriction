"""Independent evaluator: never imports the training task or circuit generator."""
import argparse,collections,functools,hashlib,json,math
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
def read(p):
 r=json.loads(Path(p).read_text());w={k:np.asarray(v,dtype='f') for k,v in r['weights'].items()};return r,w
def independent_oracle(ch,bits):
 # Recursive evaluator supports arbitrary vertex numbering, fan-out and repeated operands.
 B=len(bits);N=len(ch);leaves=np.flatnonzero(ch[:,0]<0);assert bits.shape==(B,len(leaves));slot={v:i for i,v in enumerate(leaves)}
 @functools.lru_cache(None)
 def visit(i):
  a,b=ch[i]
  return bits[:,slot[i]] if a<0 else np.logical_not(np.logical_and(visit(int(a)),visit(int(b)))).astype(int)
 return np.stack([visit(i) for i in range(N)],1)
def encode(ch,bits):
 # Does not call the oracle. Only observed external inputs plus gate tags.
 leaf=ch[:,0]<0;x=np.zeros((len(bits),len(ch),3),'f');x[:,leaf,0]=1-bits;x[:,leaf,1]=bits;x[:,~leaf,2]=1
 assert np.all(x[:,~leaf]==[0,0,1])
 return x
def decode(w,h):
 z=h@w['out']+w['ob']
 if w['out'].ndim==1:return np.exp(-np.logaddexp(0.,-z))
 z=z-z.max(-1,keepdims=True);p=np.exp(z);return (p/p.sum(-1,keepdims=True))[...,1]
def step(w,x,ch,h,scalar=False):
 near=w['near'] if 'near' in w else w['left']
 if scalar:
  q=np.zeros_like(h)
  for i,(a,b) in enumerate(ch):
   for j in range(len(h)):
    n=np.zeros(h.shape[-1],'f') if a<0 else h[j,a]+h[j,b]
    q[j,i]=np.tanh(h[j,i]@w['self']+n@near+(x[j,i]@w['obs']+w['bias']))
  return q
 idx=np.flatnonzero(ch[:,0]>=0);a,b=ch[idx].T;n=np.zeros_like(h);n[:,idx]=h[:,a]+h[:,b]
 return np.tanh(h@w['self']+n@near+(x@w['obs']+w['bias']))
def depths(ch):
 @functools.lru_cache(None)
 def visit(i):
  a,b=ch[i];return 0 if a<0 else 1+max(visit(int(a)),visit(int(b)))
 return np.array([visit(i) for i in range(len(ch))])
def execute(w,ch,bits,T=None,trace=False,scalar=False):
 x=encode(ch,bits);H=len(w['bias']);h=np.zeros((*x.shape[:2],H),'f');D=depths(ch);y=independent_oracle(ch,bits);T=T or 2*(int(D.max())+1);hist=[]
 for t in range(1,T+1):
  h=step(w,x,ch,h,scalar);p=decode(w,h);g=p>.5
  if trace:hist.append(dict(tick=t,hidden=h.tolist(),p1=p.tolist(),greedy=g.astype(int).tolist(),correct=(g==y).astype(int).tolist()))
 return p,h,y,hist
def nand(a,b,ch):
 i=len(ch);ch.append((a,b));return i
def xor(a,b,ch):
 k=nand(a,b,ch);return nand(nand(a,k,ch),nand(b,k,ch),ch)
def example_ch():
 # XOR(a,b) then NAND(XOR, c), then inverter: equivalent to (a xor b) AND c.
 ch=[(-1,-1)]*3;q=xor(0,1,ch);r=nand(q,2,ch);o=nand(r,r,ch);return np.array(ch),o
def parity(n):
 ch=[(-1,-1)]*n;q=0
 for i in range(1,n):q=xor(q,i,ch)
 return np.array(ch),q
def random_graph(rng,n=8,gates=100):
 ch=[(-1,-1)]*n
 for i in range(gates):
  # Include short and long edges, repeated operands and real sharing.
  a=int(rng.integers(len(ch)));b=int(rng.integers(len(ch)));ch.append((a,b))
 return np.array(ch)
def core(w):
 all8=(np.arange(256)[:,None]>>np.arange(8))&1;g=np.random.default_rng(900997);rows=[];pool=[[],[]]
 for j in range(12):
  ch=random_graph(g);p,h,y,_=execute(w,ch,all8);z=p>.5;gate=ch[:,0]>=0
  # No task generator, no balanced-label rejection; all 256 input assignments.
  rows.append(dict(id=j,depth=int(depths(ch).max()),gate_outputs=int(gate.sum()*len(all8)),gate_correct=int((z[:,gate]==y[:,gate]).sum()),all_correct=int((z[:,gate]==y[:,gate]).all(1).sum()),variable_gates=int(np.sum(np.any(y[:,gate]!=y[0,gate],axis=0))),truth_ones=int(y[:,gate].sum())))
  for c in (0,1):pool[c].append(h[y==c])
  if j==0:
   perm=g.permutation(len(ch));mp=np.empty(len(ch),int);mp[perm]=np.arange(len(ch));cp=ch[perm];cp=np.where(cp>=0,mp[cp.clip(0)],-1);oldleaf=np.flatnonzero(ch[:,0]<0);newleaf=perm[cp[:,0]<0];bp=all8[:,np.searchsorted(oldleaf,newleaf)];pp,_,yy,_=execute(w,cp,bp);assert np.array_equal(yy,y[:,perm]);permutation=dict(max_prob_diff=float(np.max(np.abs(pp-p[:,perm]))),greedy_exact=bool(np.array_equal(pp>.5,p[:,perm]>.5)))
 # Long NOT chain: flip only one bit, same graph; every depth must alternate.
 ch=np.array([(-1,-1)]+[(i,i) for i in range(64)]);b=np.array([[0],[1]]);p,h,y,trace=execute(w,ch,b,trace=True)
 diff=[];correct=[]
 for i in range(len(ch)):
  ds=[t['tick'] for t in trace if t['hidden'][0][i]!=t['hidden'][1][i]]
  ps=[t['tick'] for t in trace if t['greedy'][0][i]!=t['greedy'][1][i]]
  cs=[t['tick'] for t in trace if not all(t['correct'][j][i] for j in (0,1))]
  diff.append(min(ds) if ds else None);correct.append(dict(depth=i,first_hidden_difference=min(ds) if ds else None,first_decoded_difference=min(ps) if ps else None,first_persistent_correct=(max(cs)+1 if cs and max(cs)<len(trace) else 1 if not cs else None),final_correct=bool(np.all((p[:,i]>.5)==y[:,i]))))
 assert all(t is None or t>=i+1 for i,t in enumerate(diff))
 # Exhaustive parity, and counterfactual same-Hamming-weight examples with different output.
 ch,o=parity(8);p,_,y,_=execute(w,ch,all8);assert np.array_equal(y[:,o],all8.sum(1)%2)
 parity_result=dict(root_correct=int(((p[:,o]>.5)==y[:,o]).sum()),all_gates_correct=int(((p[:,ch[:,0]>=0]>.5)==y[:,ch[:,0]>=0]).all(1).sum()),n=256)
 ch,o=example_ch();example_bits=(np.arange(8)[:,None]>>np.arange(3))&1;p,_,y,tr=execute(w,ch,example_bits,trace=True);assert np.array_equal(y[:,o],(example_bits[:,0]^example_bits[:,1])&example_bits[:,2])
 ps,_,_,_=execute(w,ch,example_bits,scalar=True);scalar_diff=float(np.max(np.abs(ps-p)))
 # Actual settled child states from the random DAG executions; test parent dynamics
 # against all four combinations, initialized at random points in [-1,1].
 rng=np.random.default_rng(84001);sets=[np.concatenate(a) for a in pool];H=len(w['bias']);local=[]
 for a in (0,1):
  for b in (0,1):
   c=1-a*b;k=4096;L=sets[a][rng.integers(len(sets[a]),size=k)];R=sets[b][rng.integers(len(sets[b]),size=k)];h=rng.uniform(-1,1,(k,H)).astype('f');near=w['near'] if 'near'in w else w['left'];bx=w['obs'][2]+w['bias'];rec=[]
   for t in range(1,17):
    h=np.tanh(h@w['self']+(L+R)@near+bx);p=decode(w,h);rec.append(dict(tick=t,correct=int(((p>.5)==c).sum()),p_min=float(p.min()),p_max=float(p.max())))
   local.append(dict(a=a,b=b,y=c,records=rec))
 return dict(dag_rows=rows,permutation=permutation,not_chain=correct,parity=parity_result,small_example=dict(children=ch.tolist(),bits=example_bits.tolist(),output=o,truth=y.tolist(),trace=tr,scalar_max_prob_difference=scalar_diff),local_counterfactual=local)
def main():
 p=argparse.ArgumentParser();p.add_argument('--out',required=True);p.add_argument('--policy',action='append',required=True);a=p.parse_args();R=[]
 for f in a.policy:
  r,w=read(f);d=core(w);d.update(file=f,seed=r['seed'],mode=r['mode'],width=len(w['bias']),source_sha256=hashlib.sha256(Path(f).read_bytes()).hexdigest());R.append(d);print(Path(f).name,sum(v['gate_correct'] for v in d['dag_rows']),sum(v['gate_outputs'] for v in d['dag_rows']),d['parity'],d['not_chain'][-1],flush=True)
 Path(a.out).write_text(json.dumps(R,indent=2)+'\n')
if __name__=='__main__':main()
