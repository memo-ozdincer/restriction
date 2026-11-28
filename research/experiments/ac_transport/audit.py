"""Bounded independent suffix-search audit, no model labels or training."""
from collections import deque, Counter
from pathlib import Path
import argparse,json,random,itertools,time
from transport import *

def legal(p):
    """Same semantic mask as frozen network, including native no-op proposals."""
    for k1,a in enumerate(p[0],1):
        for k2,b in enumerate(p[1]):
            if a==-b:
                for i in (0,1):yield encode(i,0,k1,k2)
            if a==b:
                for i in (0,1):yield encode(i,1,k1,-k2-1)

def shortest(p,maxdepth=3,maxnodes=200):
    if trivial(p):return [],0
    queue=deque([(p,())]);seen={p};n=0
    while queue and n<maxnodes:
        state,path=queue.popleft()
        if len(path)>=maxdepth:continue
        n+=1
        for m in legal(state):
            q=step(state,m)
            if q in seen:continue
            nxt=path+(m,)
            if trivial(q):
                goal,ops,_=replay(p,nxt);assert trivial(goal)
                return list(nxt),n
            seen.add(q);queue.append((q,nxt))
    return None,n

def walk(p,t,rng):
    for _ in range(t):
        ms=list(legal(p))
        if trivial(p) or not ms:break
        p=step(p,rng.choice(ms))
    return p

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--out",required=True);args=ap.parse_args()
    out=Path(args.out)
    panel=json.loads((out/"panel.json").read_text())["records"]
    allrows=[]
    for f in out.glob("rollouts_*.json"):allrows.extend(json.loads(f.read_text())["rows"])
    assert len({r['index'] for r in allrows})==len(allrows)
    candidates=[(r["index"],ri,int(t),p) for r in allrows for ri,rr in enumerate(r["rows"]) if not rr["success"] for t,p in rr["snapshots"].items()]
    rng=random.Random(20261129);rng.shuffle(candidates)
    rows=[];t0=time.monotonic()
    for i,ri,t,p in candidates[:64]:
        p=tuple(tuple(w) for w in p); root=tuple(tuple(w) for w in panel[i]["root"])
        q=walk(root,t,rng)
        a,an=shortest(p,min(3,150-t));b,bn=shortest(q,min(3,150-t))
        rows.append(dict(index=i,rollout=ri,t=t,label=panel[i]["label"],policy_state=p,policy_suffix=a,policy_nodes=an,random_state=q,random_suffix=b,random_nodes=bn))
        print(i,ri,t,a is not None,b is not None,round(time.monotonic()-t0,3),flush=True)
    (out/"suffix_audit.json").write_text(json.dumps(dict(total_failed_snapshots=len(candidates),seed=20261129,budget=dict(maxnodes=200,maxdepth=3),rows=rows,wall_seconds=time.monotonic()-t0),separators=(",",":")))
if __name__=="__main__":main()
