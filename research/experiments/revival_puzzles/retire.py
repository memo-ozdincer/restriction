"""Single-factor revival retirement, otherwise reuse initial runner."""
import argparse, copy, hashlib, json, time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import run as r
import base as b
MODES=('adaptive-suffix-switch','adaptive-full-switch')
Parent=r.Bank

class RetiringBank(Parent):
    def __init__(self):super().__init__();self.retired=set();self.events={};self.retired_prefixes={}
    def put(self,root,depth,state,prefix,rng):
        if (root,depth,state) in self.retired:return
        super().put(root,depth,state,prefix,rng)
    def pick(self,root,adaptive,u,rng):
        original=self.data[root]
        filtered={k:v for k,v in original.items() if (root,*k) not in self.retired}
        self.data[root]=filtered
        try:return super().pick(root,adaptive,u,rng)
        finally:self.data[root]=original
    def update(self,root,k,w,n,u):
        key=(root,*k);event=self.events.setdefault(key,[-1,-1,0,0,0])
        if key in self.retired:
            # Another group selected the same key before any result in this update was available.
            assert event[1]==u
            event[2]+=1;event[3]+=n;event[4]+=w;return
        super().update(root,k,w,n,u)
        event[2]+=1;event[3]+=n;event[4]+=w
        if w:
            event[1]=u;self.retired.add((root,*k));self.retired_prefixes[(root,*k)]=self.data[root].pop(k)[0];assert event[0]<0 or event[0]<=u
        elif event[0]<0:event[0]=u

def worker(item):
    seed,mode,p,bank,pre,post=item;q=copy.deepcopy(p);bank=copy.deepcopy(bank);mid=pre+int(post*2/3)
    first=r.phase(q,bank,seed,pre,mid,mode);sw=b.exact(q).tolist();sw_digest=q.digest()
    second=r.phase(q,bank,seed,mid,pre+post,'ordinary');fin=b.exact(q).tolist()
    return dict(seed=seed,mode=mode+'-retire',fork=p.digest(),switch_digest=sw_digest,final_digest=q.digest(),first=first,second=second,switch=sw,values=fin,weights=[w.tolist() for w in q.w],bank=[[root,d,s,*v] for root,rows in bank.data.items() for (d,s),v in rows.items()],retire_events=[[root,d,s,*e] for (root,d,s),e in sorted(bank.events.items())],retired_prefixes=[[root,d,s,pr] for (root,d,s),pr in sorted(bank.retired_prefixes.items())])
def main():
    a=argparse.ArgumentParser();a.add_argument('--domain',required=True,choices=['sliding','sokoban']);a.add_argument('--out',type=Path,required=True);a.add_argument('--workers',type=int,default=8);a.add_argument('--pre',type=int,default=600);a.add_argument('--post',type=int,default=900);a.add_argument('--seeds',type=int,nargs='+',default=r.SEEDS);args=a.parse_args();r.setup(args.domain);st=time.monotonic();r.Bank=RetiringBank
    import multiprocessing as mp
    ctx=mp.get_context('fork')
    with ProcessPoolExecutor(len(args.seeds),mp_context=ctx) as ex:pre=list(ex.map(r.common,[(s,args.pre) for s in args.seeds]))
    jobs=[(s,m,p,bank,args.pre,args.post) for s,p,bank,*_ in pre for m in MODES]
    with ProcessPoolExecutor(args.workers,mp_context=ctx) as ex:res=list(ex.map(worker,jobs))
    result=dict(domain=args.domain,H=b.H,pre=args.pre,post=args.post,train=b.TRAIN.tolist(),test=b.TEST.tolist(),dist=b.D.tolist(),states=b.ST,transition_hash=hashlib.sha256(b.T.tobytes()).hexdigest(),common=[dict(seed=s,fork=p.digest(),result=rr,values=v,bank=[[root,d,ss,*rec] for root,rows in bank.data.items() for (d,ss),rec in rows.items()]) for s,p,bank,rr,v in pre],results=res,seconds=time.monotonic()-st)
    args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(json.dumps(result,separators=(',',':')))
if __name__=='__main__':main()
