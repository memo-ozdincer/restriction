from audit import *
def main():
    a,b=[load(44,k) for k in ('ordinary','branch')];w=interp(a,b,.5)
    p=probs(w);pa,pb=probs(a),probs(b);pl=np.sqrt(pa*pb);pl/=pl.sum(1,keepdims=True)
    lp=np.log(np.maximum(p,1e-300));lp[~LEGAL]=-np.inf
    tab=T.copy();tab[~LEGAL]=N
    # Find the most probable exact path of at most H primitive steps.
    val=np.full(N+1,-np.inf);val[np.flatnonzero(G)]=0
    ptr=[]
    for h in range(H):
        q=lp+val[tab];ac=q.argmax(1);nv=np.full(N+1,-np.inf);nv[:N]=q[np.arange(N),ac];nv[np.flatnonzero(G)]=0
        ptr.append(ac);val=nv
    s=ROOT;path=[];cross=None
    for h in range(H,0,-1):
        if G[s]:break
        ac=int(ptr[h-1][s]);nxt=int(T[s,ac]);assert nxt>=0
        path.append(dict(state=s,next=nxt,words=[x.decode() for x in ST[s]],action=ac,ordinary=float(pa[s,ac]),branch=float(pb[s,ac]),midpoint=float(p[s,ac]),logit_mean=float(pl[s,ac])))
        if cross is None and LOWMASK[nxt]:cross=len(path)
        s=nxt
    assert G[s] and graph.replay(ST[ROOT],[x['action'] for x in path],11)==ST[s]
    segments={}
    for label,ss in [('prefix',path[:cross]),('suffix',path[cross:])]:
        segments[label]={k:float(np.log([r[k] for r in ss]).sum()) for k in ('ordinary','branch','midpoint','logit_mean')}
    # Original verifier and rollout code, no graph-only acceptance.
    native.CAP=11;native.ST,native.T,native.L=ST,T,L;native.LOW=LOW;native.F=F
    pol=native.Policy(44);pol.w=w
    roots=np.full(1024,ROOT,np.int32)
    rr=native.rollout([pol],roots,roots.copy(),[[]]*len(roots),64,np.random.default_rng(88801))
    res=dict(path=path,path_prob=float(np.exp(val[ROOT])),cross=cross,segment_logprob=segments,verified_sample_wins=int(rr['won'].sum()),verified_trials=1024,active_steps=rr['calls'])
    (HERE/'path_diag.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2))
if __name__=='__main__':main()
