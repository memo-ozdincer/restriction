"""Exact IDA* with frozen value-free rankings on benchmark hard states."""
from collections import deque
from pathlib import Path
import hashlib,json,time
import numpy as np

HERE=Path(__file__).resolve().parent
SOURCE=HERE.parents[1]/'standard_discovery_20261203'/'games'/'probs.npz'

def pattern(target,positions):
    adj=[[j for j in range(9) if abs(i//3-j//3)+abs(i%3-j%3)==1] for i in range(9)]
    initial=(8,)+tuple(i-1 for i in target);dist={initial:0};q=deque([initial])
    while q:
        s=q.popleft();d=dist[s]
        for dst in adj[s[0]]:
            cost=int(dst in s[1:]);v=(dst,)+tuple(s[0] if x==dst else x for x in s[1:])
            if d+cost<dist.get(v,100):
                dist[v]=d+cost
                if cost:q.append(v)
                else:q.appendleft(v)
    return np.array([dist[tuple(x)] for x in positions[:,[0,*target]]])

def ida(root,h,children):
    expanded=0; path=[root];onpath={root};limits=[]
    def descend(node,g,bound):
        nonlocal expanded
        f=g+h[node]
        if f>bound:return f
        if node==0:return -1
        expanded+=1;best=9999
        for child in children[node]:
            if child in onpath:continue
            path.append(child);onpath.add(child);z=descend(child,g+1,bound)
            if z==-1:return -1
            path.pop();onpath.remove(child);best=min(best,z)
        return best
    bound=h[root]
    while True:
        limits.append(int(bound));v=descend(root,0,bound)
        if v==-1:return expanded,path,limits
        assert v>bound;bound=v

def main():
    t=time.monotonic();data=np.load(SOURCE);st=data['states'];dist=data['dist'];ns=data['ns'].astype(int);ok=data['ok'];pos=st.argsort(axis=1)
    h=pattern((1,2,3,4),pos)+pattern((5,6,7,8),pos);assert (h<=dist).all() and (abs(h[:,None]-h[ns])[ok]<=1).all()
    rng=np.random.default_rng(6029);roots=rng.choice(np.flatnonzero(dist>=24),160,replace=False);h1=h.tolist();rows={}
    approaches={'lex':np.zeros_like(ns),'random':rng.random(ns.shape),'manhattan':data['manhattan'][ns],'conflict':data['lc'][ns]}
    for name in ('fixed-42-3','noise30-42-3'):
        p=data[name];approaches[name]=-p;approaches[name+'_reversed']=p
    targets=[int(x) for x in roots]
    for k,tiebreak in approaches.items():
        perm=np.lexsort((tiebreak,h[ns],~ok));children=[v[:n].tolist() for v,n in zip(np.take_along_axis(ns,perm,axis=1),ok.sum(1))];rows[k]=[]
        for root in targets:
            n,path,limits=ida(root,h1,children);assert len(path)-1==dist[root] and path[-1]==0 and all(y in ns[x,ok[x]] for x,y in zip(path,path[1:]))
            rows[k].append(dict(expanded=n,path=path,limits=limits))
        print(k,sum(v['expanded'] for v in rows[k]),flush=True)
    (HERE/'tile_search.json').write_text(json.dumps(dict(input_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),seed=6029,seconds=time.monotonic()-t,roots=targets,boards=st[roots].tolist(),rows=rows),separators=(',',':'))+'\n')
if __name__=='__main__':main()
