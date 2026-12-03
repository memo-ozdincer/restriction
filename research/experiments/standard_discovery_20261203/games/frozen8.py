from pathlib import Path
import sys,json,time,hashlib
import numpy as np
P=Path(__file__).resolve().parent; ROOT=P.parents[1]; sys.path.insert(0,str(ROOT/'noise_fifteen_puzzle'))
import base
MODELS=ROOT/'noise_cross_domain_panel/results/noise_sliding_tile/results'

def lc_heur(st):
    # admissible row+column disjoint conflict bounds; max cardinality matching on 3 nodes = any pair
    n=len(st);v=np.zeros(n,int)
    for orient in (0,1):
        b=st.reshape(n,3,3) if orient==0 else st.reshape(n,3,3).transpose(0,2,1)
        tgt=((b-1)//3 if orient==0 else (b-1)%3)
        along=((b-1)%3 if orient==0 else (b-1)//3)
        for r in range(3):
            conflict=np.zeros(n,bool)
            for j,k in ((0,1),(0,2),(1,2)):
                conflict|=(b[:,r,j]!=0)&(b[:,r,k]!=0)&(tgt[:,r,j]==r)&(tgt[:,r,k]==r)&(along[:,r,j]>along[:,r,k])
            v+=2*conflict
    return v

def minimum(scores,ok):
    q=np.where(ok,scores,1000000);ans=(q==q.min(1,keepdims=True))&ok
    return ans,ans/ans.sum(1,keepdims=True)

def summarize(pr,ns,ok,dist,scopes):
    shortest=ok&(dist[ns]==dist[:,None]-1)
    opt=(pr*shortest).sum(1);greedy=shortest[np.arange(len(pr)),pr.argmax(1)]
    return {k:dict(n=int(s.sum()),opt_mass=float(opt[s].mean()) if s.any() else None,greedy_opt=float(greedy[s].mean()) if s.any() else None) for k,s in scopes.items()}

def value(pr,ns,scopes):
    v=np.zeros(len(pr));v[0]=1;out={}
    for t in range(1,321):
        v=(pr*v[ns]).sum(1);v[0]=1
        if t in (16,32,64,128,320):out[str(t)]={k:float(v[s].mean()) if s.any() else None for k,s in scopes.items()}
    return out,v

def greedy_path(pr,ns,st,dist,i):
    x=i;seen=set();r=[]
    for t in range(320):
        if x==0:return dict(success=True,steps=r)
        if x in seen:return dict(success=False,steps=r,repeat=x)
        seen.add(x);a=int(pr[x].argmax());nx=int(ns[x,a]);assert tuple(st[nx])==base.move_tuple(tuple(st[x]),a,3,3)
        r.append(dict(state=st[x].tolist(),distance=int(dist[x]),action=a,prob=float(pr[x,a])));x=nx
    return dict(success=False,steps=r)

def main():
    t=time.time();st,dist,ns,ok=base.enumerate_states(3,3);assert len(st)==181440 and dist.max()==31
    pos=np.arange(9);tar=(st-1)%9;mh=(np.abs(tar//3-pos//3)+np.abs(tar%3-pos%3))*(st!=0);mh=mh.sum(1);assert np.all(mh<=dist)
    lc=mh+lc_heur(st);assert np.all(lc<=dist)
    shortest=ok&(dist[ns]==dist[:,None]-1);assert np.all(shortest[dist>0].any(1));bench={};masks={}
    z=mh.copy()
    for k in (1,2,3):
        mask,pr=minimum(z[ns],ok);bench[f'M{k}']=pr;masks[f'M{k}']=mask;z=np.where(ok,z[ns],1000000).min(1)
    masks['LC'],bench['LC']=minimum(lc[ns],ok);bench['random']=ok/ok.sum(1,keepdims=True)
    scopes={'all':dist>0}
    for lo,hi in ((1,6),(7,12),(13,20),(21,31)):scopes[f'd{lo}-{hi}']=(dist>=lo)&(dist<=hi)
    for k in ('M1','M2','M3','LC'):scopes['trap_'+k]=(dist>0)&~(shortest&masks[k]).any(1)
    scopes['trap_M123']=(dist>0)&~(shortest&(masks['M1']|masks['M2']|masks['M3'])).any(1)
    scopes['trap_all']=scopes['trap_M123']&scopes['trap_LC'];probs={};results={};examples={}
    def record(k,p):
        assert np.allclose(p.sum(1),1) and np.all(p[~ok]==0)
        p=p.astype(float);p/=p.sum(1,keepdims=True);res,ev=value(p,ns,scopes);results[k]={'one_step':summarize(p,ns,ok,dist,scopes),'success':res};probs[k]=p.astype('f')
        if k not in bench:
            ids=np.flatnonzero(scopes['trap_all']&shortest[np.arange(len(p)),p.argmax(1)])
            # deterministic top exact finite-horizon success, plus distance extremum.
            chosen=np.unique(np.r_[ids[np.argsort(ev[ids])[-3:]],ids[np.argsort(dist[ids])[-3:]]])
            examples[k]=[dict(id=int(i),board=st[i].tolist(),dist=int(dist[i]),manhattan=int(mh[i]),LC=int(lc[i]),p=p[i].tolist(),optimal=shortest[i].tolist(),neighbors_distance=dist[ns[i]].tolist(),heuristic_actions={a:masks[a][i].tolist() for a in masks},success320=float(ev[i]),greedy=greedy_path(p,ns,st,dist,i)) for i in chosen]
        print(k,'all',results[k]['success']['320']['all'],'trap_all',results[k]['one_step']['trap_all'],flush=True)
    for k,p in bench.items():record(k,p)
    x=base.features(st,3,3);bl=st.argmin(1);ix,val=base.grid(3,3)
    for typ in ('fixed','noise30'):
        for seed in (42,43,44,45):
            f=MODELS/f'{typ}-{seed}.json';w={k:np.array(v,'f') for k,v in json.loads(f.read_text())['weights'].items()}
            for ticks in (3,6):
                p=np.concatenate([base.forward(w,b,c,ix,val,ticks)[0] for b,c in zip(np.array_split(x,64),np.array_split(bl,64))]);record(f'{typ}-{seed}-{ticks}',p)
    np.savez_compressed(P/'probs.npz',states=st.astype('B'),dist=dist.astype('B'),manhattan=mh.astype('B'),lc=lc.astype('B'),ns=ns.astype('I'),ok=ok,**probs)
    (P/'results.json').write_text(json.dumps(dict(seconds=time.time()-t,source_sha256=hashlib.sha256(Path(base.__file__).read_bytes()).hexdigest(),weights={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in MODELS.glob('*.json') if f.name.startswith(('fixed-','noise30-'))},scopes={k:int(v.sum()) for k,v in scopes.items()},results=results,examples=examples),indent=2))
if __name__=='__main__':main()
