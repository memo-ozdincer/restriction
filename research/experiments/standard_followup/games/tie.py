from pair import *
from boxoban_graph import htables, heuristic

def normalize(p):
    return p / p.sum(1,keepdims=True)

def main(board):
    states,ns,ok,go,d,acts=build(board)
    get_h=database(board);h=np.array([get_h(*s) for s in states]);v=np.where(ok,h[ns],INF+1);best=ok&(v==v.min(1,keepdims=True))
    pal=normalize(best);v0=go.astype(float);base=[v0]
    for _ in range(80):
        z=(pal*base[-1][ns]).sum(1);z[go]=1;base.append(z)
    res={'uniform':dict(optimal=float(base[d[0]][0]),p80=float(base[80][0]))}
    for model in ('fixed-43','noise-44'):
        native=normalize(probs(load(MODELS/(model+'.json')),board,states).astype(float))
        masked=normalize(np.maximum(native,1e-80)*best);inverse=masked.copy()
        for j in np.flatnonzero(best.sum(1)>1):
            inds=np.flatnonzero(best[j]);vals=masked[j,inds];ordered=np.sort(vals)
            for a in np.unique(vals):
                ix=vals==a
                lo=int((vals<a).sum());hi=lo+int(ix.sum());inverse[j,inds[ix]]=ordered[::-1][lo:hi].mean()
        for arm,p in [('native',native),('tie',masked),('inverse',inverse)]:
            z=go.astype(float)
            for tick in range(1,81):
                z=(p*z[ns]).sum(1);z[go]=1
                if tick==d[0]:optimal=z[0]
            res[model+'_'+arm]=dict(optimal=float(optimal),p80=float(z[0]))
        # The sum of native-tie occupancy times one-step difference in baseline
        # continuation value equals the entire 80-step root gap (telescoping).
        occ=np.zeros(len(states));occ[0]=1;total=0;hi=-1;witness=None
        for elapsed in range(80):
            value=base[79-elapsed][ns];contrib=occ*((masked-pal)*value).sum(1);contrib[go]=0;total+=contrib.sum()
            j=int(contrib.argmax())
            if contrib[j]>hi:
                hi=float(contrib[j]);witness=dict(tick=elapsed,boxes=states[j][0],player=states[j][1],occupancy=float(occ[j]),contribution=hi,actions=[dict(push=list(a[:2]),h=int(v[j,k]),distance=int(d[ns[j,k]]),native=float(native[j,k]),conditioned=float(masked[j,k]),baseline_continuation=float(value[j,k])) for k,a in enumerate(acts[j])])
            occ=np.bincount(ns.ravel(),weights=(occ[:,None]*masked).ravel(),minlength=len(states))
        assert abs(total-(res[model+'_tie']['p80']-res['uniform']['p80']))<1e-8
        res[model+'_tie']['largest_decision']=witness
    (HERE/f'tie_{board[0]}.json').write_text(json.dumps(res,indent=2)+'\n')
if __name__=='__main__':
    main(next(b for b in parse_all() if b[0]==int(sys.argv[1])))
