import argparse,hashlib,importlib.util,json,time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location('scale',ROOT/'scale.py');scale=importlib.util.module_from_spec(s);s.loader.exec_module(scale)
SPECS=[('mul',64,'carrysave','none',4),('sort',64,'bitonic','none',4),('add',1024,'prefix','none',4),('add',256,'ripple','none',4),('dag',100000,'10-256-0','none',4)]
def execute(w,ch,outs,x,T):
 B,N,_=x.shape;H=len(w['bias']);h=np.zeros((B,N,H),'f');bx=x@w['obs']+w['bias'];ix=np.flatnonzero(ch[:,0]>=0);a,b=ch[ix].T
 for _ in range(T):
  near=np.zeros_like(h);near[:,ix]=h[:,a]+h[:,b];h=np.tanh(h@w['self']+near@w['left']+bx)
 z=h[:,outs]@w['out']+w['ob'];p=np.exp(z-z.max(-1,keepdims=True));return p/p.sum(-1,keepdims=True)
def main(a):
 kind,n,style,t,N=SPECS[a.spec];ch,o,x,y,D,meta=scale.bank(kind,n,style,t,N,66100+n);r=json.loads(Path(a.policy).read_text());w={k:np.array(v,'f') for k,v in r['weights'].items()};p=np.concatenate([execute(w,ch,o,x[i:i+2],2*(D+1)) for i in range(0,len(x),2)]);g=p.argmax(-1)==y;q=np.take_along_axis(p,y[:,:,None],axis=-1).squeeze(-1).astype('d');out=dict(kind=kind,width=n,mode=r['mode'],seed=r['seed'],parameters=r['parameters'],meta=meta,n=N,greedy_word=int(g.all(1).sum()),greedy_bit=float(g.mean()),expected_word=float(q.prod(1).mean()),policy_sha256=hashlib.sha256(Path(a.policy).read_bytes()).hexdigest());Path(a.out).write_text(json.dumps(out)+'\n');print(a.spec,r['mode'],r['seed'],out['greedy_word'],N,flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--spec',type=int,required=True);p.add_argument('--policy',required=True);p.add_argument('--out',required=True);main(p.parse_args())
