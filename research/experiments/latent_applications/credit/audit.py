"""Gradient transfer across native, renamed, and distinct same-answer computations."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import time

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
SRC = HERE.parents[1] / "latent_block_schedule_20261202"
sys.path.insert(0, str(SRC))
import base

def encode(start, cycles, order):
    nxt = {v: cycle[(i+1)%len(cycle)] for cycle in cycles for i,v in enumerate(cycle)}
    x = np.zeros((1,9,33),dtype=np.float64)
    x[0,0,start] = x[0,0,-1] = 1
    for i,k in enumerate(order,1):
        x[0,i,k] = x[0,i,16+nxt[k]] = 1
    return torch.from_numpy(x)

def setup(rng):
    cycle = rng.choice(16,8,replace=False).tolist()
    start, answer = cycle[0], cycle[4]
    others = [v for v in cycle if v not in (start,answer)]
    order = rng.permutation(cycle).tolist()
    def recode():
        perm = dict(zip(others,rng.permutation(others).tolist()))
        return [perm.get(v,v) for v in cycle]
    other = rng.permutation(others).tolist()
    cycles = dict(native=[cycle],rename=[recode()],same_family=[recode()],
                  other=[[start,answer,other[0]],other[1:]])
    xs = {k:encode(start,v,order) for k,v in cycles.items()}
    xs['row'] = encode(start,[cycle],list(reversed(order)))
    for x in xs.values():
        assert base.oracle(x.numpy(),4).item()==answer
    return xs,answer,cycles,order

def grad(model,blocks,x,y):
    with torch.no_grad():
        z=model.enc(x)
    q,rows=z[:,:1],z[:,1:]
    for block in blocks:
        q=block(q,torch.cat((q,rows),dim=1))
    logits=model.out(model.final(q[:,0]))[0]
    lp=logits.log_softmax(0)[y]
    pars=[p for b in blocks for p in b.parameters()]
    gs=torch.autograd.grad(lp,pars)
    size=len(list(blocks[0].parameters()))
    result=torch.stack([torch.cat([g.flatten() for g in gs[i:i+size]]) for i in range(0,len(gs),size)])
    return result,dict(correct=bool(logits.argmax()==y),lp=float(lp.detach()))

def finite(model,d,x,y,h):
    clone=copy.deepcopy(model)
    with torch.no_grad():
        flat=torch.nn.utils.parameters_to_vector(clone.block.parameters())
        torch.nn.utils.vector_to_parameters(flat + h*d,clone.block.parameters())
        return float(clone(x,4)[0].log_softmax(0)[y])

def main():
    start=time.time()
    torch.set_num_threads(1)
    path=SRC/'trajectory/results/pointer/42-rl.pt'
    m=base.Model('static')
    w=torch.load(path,map_location='cpu',weights_only=True)['t600']
    m.load_state_dict(w)
    assert base.digest(m)==json.loads(path.with_suffix('.json').read_text())['hashes']['t600']
    m.double().eval()
    blocks=[copy.deepcopy(m.block) for _ in range(4)]
    rng=np.random.default_rng(84019)
    rows=[]
    checked=False
    for i in range(96):
        xs,y,cycles,order=setup(rng)
        gs,summary=grad(m,blocks,xs['native'],y)
        total=gs.sum(0)
        d=total/total.norm()
        row=dict(index=i,answer=y,cycles=cycles,order=order,native=summary)
        for k,x in xs.items():
            g,z=grad(m,blocks,x,y)
            matrix=g@gs.T/total.norm()
            slope=matrix.sum().item()
            row[k]=dict(**z,slope=slope,cosine=slope/g.sum(0).norm().item(),
                        per_call_matrix=matrix.tolist())
            if k=='row':
                assert torch.allclose(g,gs,rtol=1e-8,atol=1e-9)
            if k=='rename' and (i==0 or (slope<0 and not checked)):
                h=1e-5
                up=finite(m,d,x,y,h)
                down=finite(m,d,x,y,-h)
                observed=(up-down)/(2*h)
                assert abs(observed-slope)<1e-6*max(1,abs(slope)),(observed,slope)
                row[k]['centered']=observed
                if slope<0:
                    checked=True
        rows.append(row)
    out=dict(weights=hashlib.sha256(path.read_bytes()).hexdigest(),seed=84019,
             torch=torch.__version__,seconds=time.time()-start,rows=rows)
    (HERE/'raw.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
    for k in xs:
        print(k,sum(r[k]['slope']<0 for r in rows),round(float(np.median([r[k]['cosine'] for r in rows])),3))
if __name__=='__main__':
    main()
