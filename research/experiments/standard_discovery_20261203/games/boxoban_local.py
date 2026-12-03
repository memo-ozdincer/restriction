from boxoban import *
from functools import lru_cache

def rollout_local(b,rd,k,eps,reps=32):
    i,f,g,bb,pp,_=b;H=lambda b:heuristic(b,rd)
    @lru_cache(None)
    def children(b,p):return tuple((bn,min(reach(f,bn,pn,10))) for bn,pn in map(lambda a:apply(b,a),actions(f,b,p,10)))
    @lru_cache(None)
    def val(b,p,h):
        if b==g:return 0
        if h==0:return H(b)
        ns=children(b,p)
        return min((val(u,v,h-1) for u,v in ns),default=100000)
    seeds=np.random.default_rng(763553); # same seed across levels requires same bank packing, below instead shared precomputed uniforms passed in
    U=UNIFORM[i];rows=[]
    for j in range(reps):
        b0,p0=bb,pp;trace=[];pushes=[]
        for t in range(80):
            if b0==g:break
            aa=actions(f,b0,p0,10)
            if not aa:break
            ns=[apply(b0,a) for a in aa];h=np.array([val(bn,min(reach(f,bn,pn,10)),k-1) for bn,pn in ns]);opt=h==h.min();p=(1-eps)*opt/opt.sum()+eps/len(aa);a=aa[min(int((U[t,j]>=np.cumsum(p)).sum()),len(aa)-1)];trace.extend(a[3]);pushes.append(a[:2]);b0,p0=apply(b0,a)
        assert replay(f,bb,pp,trace,10)==(b0,p0);rows.append(dict(win=b0==g,pushes=pushes))
    return dict(wins=sum(r['win'] for r in rows),rows=rows,lookahead_cache=val.cache_info()._asdict())
def main():
    t=time.time();bs=[b for b in parse() if b[0] in (353,607,959)];tabs=[htables(b[1],b[2],10) for b in bs];global UNIFORM
    U=np.random.default_rng(763553).random((80,96));UNIFORM={b[0]:U[:,i*32:(i+1)*32] for i,b in enumerate(bs)};fup=json.load(open(P/'boxoban_followup.json'));res={};successors={}
    for b,(_,rd) in zip(bs,tabs):
        i=b[0];res[i]={}
        for k in (1,2,3,4):
            for eps in (0,.1):
                key=f'{k}-{eps}';res[i][key]=rollout_local(b,rd,k,eps);print(i,key,res[i][key]['wins'],flush=True)
        if i not in (607,959):continue
        r=next(x for x in fup['examples'][str(i)] if x['arm']=='model-fixed-43-6');p=next(x for x in r['trace'] if x['next']>x['min_neighbor']);bb=tuple(p['boxes']);pp=p['player'];ac=actions(b[1],bb,pp,10);successors[i]={'state':p,'moves':[]}
        for a in ac:
            bn,pn=apply(bb,a);rr=astar((i,b[1],b[2],bn,pn,None),rd,20000);successors[i]['moves'].append(dict(move=a[:2],bound=heuristic(bn,rd),**rr));print(i,a[:2],rr.get('solved'),rr.get('pushes'),rr.get('exhausted'),rr['expanded'],flush=True)
    (P/'boxoban_local.json').write_text(json.dumps(dict(seconds=time.time()-t,results=res,successors=successors),indent=2))
if __name__=='__main__':main()
