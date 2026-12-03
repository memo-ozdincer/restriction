"""Two-box projection database and exact evaluation of induced policies."""
from collections import deque
from itertools import combinations
from functools import lru_cache
from pathlib import Path
import argparse, json, sys, time
import numpy as np

HERE = Path(__file__).resolve().parent
PREV = HERE.parents[1] / 'standard_discovery_20261203' / 'games'
sys.path.insert(0, str(PREV))
from boxoban_disjoint import parse_all
from boxoban_graph import build, load, MODELS, probs, reach, actions, apply, replay

INF = 99999
PARTS = (((0,1),(2,3)), ((0,2),(1,3)), ((0,3),(1,2)))


def database(board):
    _, floor, goals, _, _, _ = board
    @lru_cache(None)
    def region(boxes):
        cells = floor.difference(boxes)
        representatives = {}
        while cells:
            region = reach(floor, boxes, min(cells), 10)
            representatives.update(dict.fromkeys(region, min(region)))
            cells.difference_update(region)
        return representatives

    distances = []
    pairs = list(combinations(goals, 2))
    for target in pairs:
        dist = {(target, p): 0 for p in set(region(target).values())}
        queue = deque(dist)
        while queue:
            boxes, p = queue.popleft()
            d = dist[boxes, p]
            for box in boxes:
                for direction in (-10,10,-1,1):
                    source = box-direction
                    behind = source-direction
                    if region(boxes).get(source) != p or behind not in floor or behind in boxes:
                        continue
                    previous = tuple(sorted(source if x==box else x for x in boxes))
                    key = previous, region(previous)[behind]
                    if key not in dist:
                        dist[key] = d+1
                        queue.append(key)
        distances.append(dist)

    def estimate(boxes, player):
        best = 0
        for left, right in PARTS:
            a,b = [tuple(boxes[i] for i in indices) for indices in (left,right)]
            ak,bk = (a,region(a)[player]), (b,region(b)[player])
            v = min(distances[k].get(ak,INF) + distances[5-k].get(bk,INF) for k in range(6))
            best = max(best,v)
        return min(best,INF)
    return estimate


def measure(board):
    started = time.monotonic()
    estimate = database(board)
    graph = build(board)
    if graph is None:
        return sampled(board, estimate, started)
    states, ns, ok, goal, d, acts = graph
    h = np.asarray([estimate(*state) for state in states]); feasible = d >= 0
    assert np.all(h[feasible]<=d[feasible])
    dead = np.array([not row for row in acts]) & ~goal
    scores = h.copy(); measured={}; witness={}
    target = ((36,46,58,64),16)
    j = states.index(target) if board[0]==959 else None
    for depth in range(1,9):
        values = np.where(ok,scores[ns],INF+1)
        scores=values.min(1);scores[goal]=0;scores[dead]=INF
        if depth not in (1,8):continue
        weights = ok & (values == values.min(1,keepdims=True)); p = weights/weights.sum(1,keepdims=True)
        measured[str(depth)] = root_prob(p, ns, goal)
        if j is not None:
            witness[str(depth)] = [[a[0],a[1],int(values[j,k]),int(d[ns[j,k]]),float(p[j,k])] for k,a in enumerate(acts[j])]
    for model in ('fixed-43','noise-44'):
        p = probs(load(MODELS/(model+'.json')),board,states).astype(float);p/=p.sum(1,keepdims=True)
        measured[model] = root_prob(p,ns,goal)
    return dict(id=board[0],states=len(states),feasible=int(feasible.sum()),exact_deadlocks=int((~feasible).sum()),detected_deadlocks=int((h==INF).sum()),root_exact=int(d[0]),root_bound=int(h[0]),p80=measured,witness=witness,seconds=time.monotonic()-started)


def root_prob(p, ns, goal):
    v=goal.astype(float)
    for _ in range(80):
        v=(p*v[ns]).sum(1);v[goal]=1
    return float(v[0])


def sampled(board,estimate,started):
    from boxoban_graph import actions, reach, apply, replay
    _,fl,g,b0,p0,_=board
    @lru_cache(None)
    def val(b,p,depth):
        if b==g:return 0
        if depth==0:return estimate(b,p)
        return min((val(*apply(b,a),depth-1) for a in actions(fl,b,p,10)),default=INF)
    rng=np.random.default_rng(55607);U=rng.random((80,16)); col=[329,530,764,305].index(board[0])*4
    raw={}
    for depth in (1,8):
        paths=[]
        for rep in range(4):
            b,p=b0,p0; walk=[]; pushes=[]
            for tick in range(80):
                aa=actions(fl,b,p,10)
                if b==g or not aa:break
                vs=[val(*apply(b,a),depth-1) for a in aa]; inds=np.flatnonzero(np.array(vs)==min(vs));idx=inds[int(U[tick,col+rep]*len(inds))];a=aa[idx]
                b,p=apply(b,a);walk+=a[3];pushes.append(a[:2])
            assert replay(fl,b0,p0,walk,10)==(b,p)
            paths.append(dict(won=b==g,pushes=pushes))
        raw[depth]=paths
    return dict(id=board[0],exact_graph=False,paths=raw,seconds=time.monotonic()-started)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('level',type=int);args=parser.parse_args()
    b=next(b for b in parse_all() if b[0]==args.level)
    result=measure(b);(HERE/f'level_{args.level}.json').write_text(json.dumps(result,indent=2)+'\n');print(result,flush=True)
