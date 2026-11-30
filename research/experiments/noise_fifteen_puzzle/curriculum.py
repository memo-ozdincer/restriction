import argparse,copy,hashlib,json,time
from pathlib import Path
import numpy as np
import run,base,scaling
KEYS=('episodes','wins','mixed','active_actions','padded_actions','node_ticks')
def phase(w,m,v,tr,ar,pr,pools,lo,hi,mode):
    counts={k:0 for k in KEYS};hist=[]
    for i in range(lo,hi+1):
        max_d=2 if i<=300 else 4 if i<=600 else 6 if i<=900 else 8
        roots=np.array([pool[int(tr.integers(len(pool)))] for pool in (pools[j] for j in tr.integers(max_d,size=8))]);g,c=run.trainbatch(w,roots,mode,ar,pr);base.update(w,m,v,g,i,.003)
        for k in counts:counts[k]+=c[k]
        if i%300==0:hist.append(dict(update=i,counts=dict(counts)))
    return counts,hist
def qeval(w,bank):
    shallow24={'pools':[dict(test=p['test']) for p in bank['pools'][2:4]]}
    shallow12={'pools':[dict(test=p['train']+p['test']) for p in bank['pools'][:2]]}
    a=run.evaluate(w,shallow12,77731,6,'shallow',replicas=64)
    b=run.evaluate(w,shallow24,77732,6,'shallow',replicas=64)
    return dict(train12=a,hold34=b,qualified=a['wins']/a['n']>=.95 and b['wins']/b['n']>=.70)
def main(a):
    bank=json.loads(Path('bank.json').read_text());pools=[np.array(p['train']+p['test'] if i<2 else p['train']) for i,p in enumerate(bank['pools'])]
    w=base.init(np.random.default_rng(a.seed),16);m={k:np.zeros_like(v) for k,v in w.items()};v=copy.deepcopy(m);tr,ar,pr=[np.random.default_rng(a.seed+j) for j in (10000,20000,30000)]
    counts,hist=phase(w,m,v,tr,ar,pr,pools,1,1500,'fixed');q=qeval(w,bank);fork=base.hash_state(w,m,v);Path(a.out).mkdir(exist_ok=True)
    R=dict(seed=a.seed,counts=counts,history=hist,qualification=q,fork=fork,weights={k:z.tolist() for k,z in w.items()});(Path(a.out)/f'{a.seed}-prefix.json').write_text(json.dumps(R)+'\n')
    print(a.seed,'qualification',q['train12']['wins'],q['train12']['n'],q['hold34']['wins'],q['hold34']['n'],q['qualified'],flush=True)
    if not q['qualified']:return
    rng_states=[copy.deepcopy(x.bit_generator.state) for x in (tr,ar,pr)]
    for mode in ('fixed','noise30'):
        ww,mm,vv=copy.deepcopy((w,m,v));rngs=[np.random.default_rng() for _ in range(3)]
        for r,s in zip(rngs,rng_states):r.bit_generator.state=copy.deepcopy(s)
        c,h=phase(ww,mm,vv,*rngs,pools,1501,2100,mode)
        out=dict(seed=a.seed,mode=mode,counts=c,history=h,fork=fork,weights={k:z.tolist() for k,z in ww.items()},qualification=qeval(ww,bank))
        (Path(a.out)/f'{a.seed}-{mode}.json').write_text(json.dumps(out)+'\n')
        print(a.seed,mode,'done',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--seed',type=int,required=True);p.add_argument('--out',default='curriculum');main(p.parse_args())
