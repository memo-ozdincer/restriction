"""Empirical basin census and exact local proof for the troublesome first bit."""
import sys
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
from synthesize import *
from itertools import product
import math
def incl(a,b):return np.all((a>=b[0])&(a<=b[1]),axis=-1)
def metric(w,h):
    return np.stack(((h@w['sum']+w['sum_b'][0])>0,(h@w['carry']+w['carry_b'][0])>0),axis=-1)
def aclass(w):
    assert len(w['bias'])==16
    off0=w['obs'][2]+w['bias'];offb=w['bias']
    return off0,offb
def exact_local(w,L,target,center,full_src=False):
    # Candidate around actual empirical endpoint; exact source center from
    # rational certified box endpoints (not float approximation).
    raw={k:dyadic(v) for k,v in w.items()};S=raw['self'];N=raw['near'];b=raw['bias'];e=Q('1e-5')
    l=tuple(tuple(Q(str(x)) for x in r) for r in L)
    if not full_src:
        c=tuple((a+b)/2 for a,b in zip(*l));l=(c,c)
    def f(x):
        z=shift(add(mul(x,S),mul(l,N)),b)
        return tuple(tuple(tanh_bound(v,bool(i))+(-e if i==0 else e) for v in r) for i,r in enumerate(z))
    # Fix proposal via exact outward expansions; closure independent of observed trajectory.
    box=tuple(tuple(Q(str(float(v)))+(-Q('1e-4') if i==0 else Q('1e-4')) for v in center) for i in range(2))
    Rq=Q('1.00002')
    box=(tuple(max(-Rq,v) for v in box[0]),tuple(min(Rq,v) for v in box[1]))
    for t in range(100):
        z=f(box)
        if contain(z,box):break
        box=(tuple(max(-Rq,min(a,v-Q('1e-6'))) for a,v in zip(box[0],z[0])),tuple(min(Rq,max(a,v+Q('1e-6'))) for a,v in zip(box[1],z[1])))
    else:return dict(proved=False,reason='closure_cap')
    tar=tuple(tuple(Q(str(x)) for x in r) for r in target)
    disjoint=any(a>b or c<d for a,b,c,d in zip(box[0],tar[1],box[1],tar[0]))
    signs=[]
    for key in ('sum','carry'):
        q=shift(mul(box,tuple((v,) for v in raw[key])),(raw[key+'_b'][0],))
        lo,hi=q[0][0],q[1][0];signs.append({'sign':1 if lo>0 else 0 if hi<0 else None,'lo':str(lo),'hi':str(hi)})
    enc=lambda v:[[str(x) for x in r] for r in v]
    return dict(proved=True,source_constraint='full L0 box' if full_src else 'exact L0 midpoint',disjoint_from_target=disjoint,zero_one_readout=signs,box=enc(box),image=enc(z),sweeps=t+1,epsilon='1e-5')
def exact_native_pair(w,L,target):
    raw={k:dyadic(v) for k,v in w.items()}
    S,N,b=raw['self'],raw['near'],raw['bias'];e=Q('1e-5');H=len(b);zero=((Q(0),)*H,(Q(0),)*H)
    l=tuple(tuple(Q(str(x)) for x in r) for r in L);tgt=tuple(tuple(Q(str(x)) for x in r) for r in target)
    offset=tuple(a+c for a,c in zip(raw['obs'][2],b));src=zero;par=zero;hist=[]
    def nonlin(z):return tuple(tuple(tanh_bound(v,bool(i))+(-e if i==0 else e) for v in r) for i,r in enumerate(z))
    for i in range(1,257):
        src,par=nonlin(shift(mul(src,S),offset)),nonlin(shift(add(mul(par,S),mul(src,N)),b))
        # source and parent updates use previous source state via tuple RHS
        hist.append(dict(t=i,source_inside=contain(src,l),parent_inside=contain(par,tgt),source_width=float(max(v-u for u,v in zip(*src))),parent_width=float(max(v-u for u,v in zip(*par)))))
        if contain(src,l) and contain(par,tgt):
            # Verify joint invariance once entering, for all src in L.
            a=nonlin(shift(mul(l,S),offset));c=nonlin(shift(add(mul(tgt,S),mul(l,N)),b))
            assert contain(a,l) and contain(c,tgt)
            enc=lambda v:[[str(x) for x in r] for r in v]
            return dict(proved=True,entry_tick=i,source_entry_image=enc(src),parent_entry_image=enc(par),history=hist,source_invariant_image=enc(a),parent_invariant_image=enc(c),epsilon='1e-5')
    return dict(proved=False,reason='entry_cap',history=hist)
def run(f):
    root=P.parent
    r=json.loads(f.read_text());z=json.loads((root/'adder_reach'/f.name).read_text());p=EX/r['source'];assert hashfile(p)==r['source_sha']==z['source_sha'];w={k:np.array(v,dtype='d') for k,v in json.loads(p.read_text())['weights'].items()}
    L=np.array(r['proposal']['L0']);target=np.array(r['proposal']['B000']);reach=np.array(z['reach']['B000']);H=len(w['bias']);rng=np.random.default_rng(71103)
    off0,offb=aclass(w);S=w['self'];N=w['near'];c=L.mean(0)
    F=lambda x,p:np.tanh(x@S+p@N+offb)
    # native frozen 2-node recurrence (actual float32 implementation arithmetic)
    W={k:x.astype(np.float32) for k,x in w.items()};s=np.zeros(H,'f');h=np.zeros(H,'f');s_hist=[s.copy()];h_hist=[h.copy()]
    for t in range(512):
        s,h=np.tanh(s@W['self']+W['obs'][2]+W['bias']),np.tanh(h@W['self']+s@W['near']+W['bias'])
        s_hist.append(s.copy());h_hist.append(h.copy())
    s_hist=np.stack(s_hist);h_hist=np.stack(h_hist)
    corners=np.array(list(product((False,True),repeat=H)),dtype=bool)
    ids=rng.choice(len(corners),2048,replace=False)
    source={'zero':np.zeros((1,H)),'global_uniform':rng.uniform(-R,R,(4096,H)),'global_corners':np.where(corners[ids],R,-R),'reachable_uniform':rng.uniform(reach[0],reach[1],(4096,H)),'reachable_corners':np.where(corners[ids],reach[1],reach[0]),'actual_prefix':h_hist[:129].astype('d')}
    rows={};arrays={};witness=[]
    for name,x in source.items():
        h=x.copy();entry=np.zeros(len(x),int);seen=incl(h,target);entry[seen]=0;ever=seen.copy();max_dist=np.zeros(len(x))
        for t in range(1,513):
            h=F(h,c);hit=incl(h,target);new=hit&~ever;entry[new]=t;ever|=hit;dist=np.maximum(np.maximum(target[0]-h,h-target[1]),0).max(1);max_dist=np.maximum(max_dist,dist)
            if t==256:
                rows[name]={'n':len(x),'inside256':int(hit.sum()),'correct256':int((~metric(w,h).any(1)).sum()),'max_distance256':float(dist.max())}
        pred=metric(w,h);resid=np.abs(F(h,c)-h).max(1);wrong=pred.any(1);alt=~hit
        rows[name].update(inside512=int(hit.sum()),ever_entry=int(ever.sum()),correct512=int((~wrong).sum()),incorrect_stable=int((wrong&(resid<1e-7)).sum()),outside_stable=int((alt&(resid<1e-7)).sum()),max_distance512=float(dist.max()),max_fixedpoint_residual=float(resid.max()),max_excursion=float(max_dist.max()))
        arrays[name+'_init']=x;arrays[name+'_end']=h;arrays[name+'_entry']=np.where(ever,entry,-1);arrays[name+'_residual']=resid;arrays[name+'_readout']=pred
        # preserve up to 4 strongest stable alternative paths per bank, prioritizing wrong logits.
        choices=np.flatnonzero(alt&(resid<1e-7))
        choices=sorted(choices,key=lambda j:(bool(wrong[j]),dist[j]),reverse=True)[:4]
        for j in choices:
            hs=[x[j].copy()]
            for t in range(512):hs.append(F(hs[-1],c))
            witness.append(dict(bank=name,index=int(j),correct=not bool(wrong[j]),endpoint=h[j].tolist(),residual=float(resid[j]),distance=float(dist[j]),trajectory=np.stack(hs).tolist()))
    adversarial={}
    for name,x in source.items():
        n=min(len(x),256);xx=x[:n]
        for mode in ('random_uniform','random_corners'):
            h=xx.copy();ever=incl(h,target)
            for t in range(512):
                cc=rng.uniform(L[0],L[1],(n,H)) if mode=='random_uniform' else np.where(rng.integers(2,size=(n,H)),L[1],L[0])
                h=F(h,cc);ever|=incl(h,target)
            row=dict(n=n,inside512=int(incl(h,target).sum()),ever_entry=int(ever.sum()),correct512=int((~metric(w,h).any(1)).sum()))
            adversarial[name+'_'+mode]=row
    # De-duplicate numerical attractor endpoints before exact local certificate attempts.
    unique=[]
    for a in sorted(witness,key=lambda y:(not y['correct'],y['distance']),reverse=True):
        if len(unique)>=4:break
        v=np.array(a['endpoint'])
        if any(np.max(np.abs(v-np.array(b['endpoint'])))<1e-5 for b in unique):continue
        certs={str(mode):exact_local(w,L,target,v,mode) for mode in (False,True)}
        unique.append(dict(bank=a['bank'],index=a['index'],endpoint=a['endpoint'],correct=a['correct'],certificates=certs))
    native=exact_native_pair(w,L,target)
    out=dict(candidate=f.name,source=r['source'],source_sha=r['source_sha'],fixed_predecessor=rows,varied_predecessor=adversarial,unique_stable_witnesses=unique,
        native_two_node_empirical=dict(source_first_entry=next((i for i,v in enumerate(s_hist) if incl(v,L)),None),parent_first_entry=next((i for i,v in enumerate(h_hist) if incl(v,target)),None),source_final_inside=bool(incl(s_hist[-1],L)),parent_final_inside=bool(incl(h_hist[-1],target)),parent_final_correct=not bool(metric(w,h_hist[-1]).any())),
        native_two_node_exact=native,raw_witness_trajectories=witness)
    arrays.update(native_source=s_hist,native_parent=h_hist)
    np.savez_compressed(P/f"{f.stem}.npz",**arrays);(P/f.name).write_text(json.dumps(out,indent=2)+'\n')
    print(f.name,rows,[(a['correct'],[(m,q['proved'],q.get('disjoint_from_target')) for m,q in a['certificates'].items()]) for a in unique],out['native_two_node_empirical'],native['proved'],flush=True)
if __name__=='__main__':
    for f in sorted((P.parent/'adder_context').glob('*.json')):
        if json.loads(f.read_text())['diagnostics']['stage']=='entry':run(f)
