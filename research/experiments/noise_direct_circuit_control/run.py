import argparse, hashlib, importlib.util,json,time,math
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
def module(name,file):
 s=importlib.util.spec_from_file_location(name,ROOT/file);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
scale=module('scale','scale.py');nand=module('nand','nand.py')
def forward(w,x,ch,o,T,cache=False,noise=None):
 B,N,_=x.shape;H=len(w['out']);h=np.zeros((B,N,H),'f');bx=x@w['obs']+w['bias'];ix=np.flatnonzero(ch[:,0]>=0);a,b=ch[ix].T;hist=[]
 for t in range(T):
  prev=h;near=np.zeros_like(h);near[:,ix]=h[:,a]+h[:,b];z=np.tanh(h@w['self']+near@w['near']+bx)
  if cache:hist.append((prev,near,z))
  h=z if noise is None else z+noise[t]
 p=nand.sigmoid(h[:,o]@w['out']+w['ob'][0]);return p,(hist,x,h[:,o],ix,a,b,o)
def backward(w,ca,dl):
 hist,x,last,ix,a,b,o=ca;H=len(w['out']);g={k:np.zeros_like(v) for k,v in w.items()};g['out']=last.reshape(-1,H).T@dl.ravel();g['ob'][0]=dl.sum();dh=np.zeros((len(x),x.shape[1],H),'f')
 np.add.at(dh.transpose(1,0,2),o,(dl[:,:,None]*w['out']).transpose(1,0,2))
 for prev,near,z in reversed(hist):
  raw=dh*(1-z*z);f=raw.reshape(-1,H);g['self']+=prev.reshape(-1,H).T@f;g['near']+=near.reshape(-1,H).T@f;g['obs']+=x.reshape(-1,3).T@f;g['bias']+=f.sum(0);dh=raw@w['self'].T;q=(raw[:,ix]@w['near'].T).transpose(1,0,2)
  np.add.at(dh.transpose(1,0,2),a,q);np.add.at(dh.transpose(1,0,2),b,q)
 return g
def evaluate(w,bank,T):
 ch,o,x,y,D,meta=bank;p=np.concatenate([forward(w,x[i:i+4],ch,o,T)[0] for i in range(0,len(x),4)]);q=np.where(y,p,1-p);g=(p>.5)==y
 return dict(exact=float(q.astype('d').prod(1).mean()),greedy=int(g.all(1).sum()),bits=float(g.mean()),n=len(y),bank_sha256=meta['bank_sha256'])
def main(a):
 r=json.loads(Path(a.policy).read_text());seed=r['seed'];kind=a.task;n=4 if kind=='mul' else 16;style='carrysave' if kind=='mul' else 'prefix';bank=scale.bank(kind,n,style,'none',64,98101+n);ch,o,x,y,D,_=bank;T=2*(D+1)
 w=nand.init(np.random.default_rng(seed),16);m={k:np.zeros_like(z) for k,z in w.items()};v={k:np.zeros_like(z) for k,z in w.items()};assert nand.digest(w,m,v)==r['initial_hash'];budget=r['counts']['forward_node_ticks']+r['counts']['backward_node_ticks'];tr,ar,pr=[np.random.default_rng(seed+j) for j in (10000,20000,30000)]
 cnt=dict(wins=0,attempts=0,mixed=0,node_ticks=0);hist={'initial':evaluate(w,bank,T)};stepcost=2*32*len(ch)*T;milestones=[math.ceil(budget/stepcost),math.ceil(5*budget/stepcost)];start=time.time()
 for t in range(1,milestones[-1]+1):
  cb,ob,x,y,Db,_=scale.bank(kind,n,style,'none',4,int(tr.integers(2**32)));assert np.array_equal(cb,ch) and np.array_equal(ob,o)
  x=np.repeat(x,8,0);y=np.repeat(y,8,0);eps=.3*pr.standard_normal((T,len(x),len(ch),16),dtype='f');p,ca=forward(w,x,ch,o,T,True,eps);act=(ar.random(p.shape)<p).astype('f');reward=(act==y).all(1).astype('f').reshape(-1,8);adv=(reward-reward.mean(1,keepdims=True)).reshape(-1)
  g=backward(w,ca,(p-act)*adv[:,None]/len(p));nand.update(w,m,v,g,t,.003);cnt['wins']+=int(reward.sum());cnt['attempts']+=len(p);cnt['mixed']+=int(((reward.sum(1)>0)&(reward.sum(1)<8)).sum());cnt['node_ticks']+=stepcost
  if t in milestones:hist[str(t)]=dict(eval=evaluate(w,bank,T),counts=dict(cnt),budget_ratio=cnt['node_ticks']/budget)
 for mode in ('fixed','noise30'):
  q=json.loads((Path(a.policy).parent/f'{mode}-{seed}.json').read_text());hist[mode]=evaluate({k:np.array(z,'f') for k,z in q['weights'].items()},bank,T)
 R=dict(task=kind,seed=seed,mode='direct_noise30',stepcost=stepcost,budget=budget,history=hist,seconds=time.time()-start);Path(a.out).write_text(json.dumps(R,indent=2)+'\n');print(kind,seed,hist,flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--task',choices=['mul','pop'],required=True);p.add_argument('--policy',required=True);p.add_argument('--out',required=True);main(p.parse_args())
