"""Budget sensitivity: same preselected snapshots, 2000 nodes and depth 12."""
import argparse,json,heapq,itertools,os,time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
from transport import *
from audit import legal,shortest

def bounded(p,maxdepth=12,maxnodes=2000):
    if trivial(p):return [],0
    counter=itertools.count(); queue=[(flatlen(p),0,next(counter),p,())];by_depth={p:0};n=0
    while queue and n<maxnodes:
        _,depth,_,state,path=heapq.heappop(queue)
        if depth!=by_depth[state] or depth>=maxdepth:continue
        n+=1
        for m in legal(state):
            q=step(state,m);d=depth+1
            if d>=by_depth.get(q,999):continue
            nxt=path+(m,)
            if trivial(q):
                goal,ops,_=replay(p,nxt);assert trivial(goal)
                return list(nxt),n
            by_depth[q]=d
            if d<maxdepth:heapq.heappush(queue,(flatlen(q),d,next(counter),q,nxt))
    return None,n

def one(r):
    out=dict(r)
    for label in ('policy','random'):
        p=tuple(tuple(w) for w in r[label+'_state'])
        path,n=bounded(p,maxdepth=min(12,150-r['t']))
        out[label+'_suffix_long']=path;out[label+'_nodes_long']=n
    print(r['index'],r['rollout'],r['t'],out['policy_suffix_long'] is not None,out['random_suffix_long'] is not None,flush=True)
    return out

def main():
    a=argparse.ArgumentParser();a.add_argument('--source',required=True);a.add_argument('--out',required=True);args=a.parse_args()
    rows=json.loads(Path(args.source).read_text())['rows'];t0=time.monotonic()
    with ProcessPoolExecutor(max_workers=16) as p:result=list(p.map(one,rows))
    Path(args.out).write_text(json.dumps(dict(rows=result,budget=dict(depth=12,expansions=2000),wall_seconds=time.monotonic()-t0),separators=(',',':')))
if __name__=='__main__':main()
