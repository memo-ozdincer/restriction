from pathlib import Path
import gzip,json,itertools
import numpy as np
HERE=Path(__file__).resolve().parent
OLD=HERE.parents[1]/'standard_discovery_20261203/combinatorial'
def main():
    with (OLD/'G55').open() as f:
        n,_=map(int,next(f).split()); a,b=(np.loadtxt(f,dtype=int)[:,:2]-1).T
    data=json.load(gzip.open(OLD/'exact_replay.json.gz'))
    path=np.array(data['raw_cuts'])
    s=path[0]
    graph=[set() for _ in s]
    for i,j in zip(a,b): graph[i].add(j);graph[j].add(i)
    def gain(ids):
        q=s.copy();q[ids]*=-1
        return int((q[a]!=q[b]).sum()-data['scores'][0])
    seen=set(np.flatnonzero(s!=path[-1]))
    components=[]
    while seen:
        stack=[seen.pop()];new=[]
        while stack:
            x=stack.pop();new.append(int(x))
            neighbors=seen.intersection(graph[x])
            stack.extend(neighbors)
            seen-=neighbors
        components.append(sorted(new))
    rows=[]
    for vertices in components:
        g=gain(vertices)
        trace=[gain(np.asarray(vertices)[path[t,vertices]!=s[vertices]].tolist()) for t in range(len(path))]
        row=dict(nodes=vertices,gain=g,trace=trace)
        if g>0 and len(vertices)<=22:
            size=1<<len(vertices)
            local=np.array([sum(s[x]*s[y] for y in graph[x]) for x in vertices])
            value=np.zeros(size,dtype=int);best=np.zeros_like(value);parents=np.zeros_like(value)
            for mask in range(1,size):
                b0=mask&-mask;index=b0.bit_length()-1;earlier=mask^b0
                correction=sum(2*s[vertices[j]]*s[vertices[index]] for j in range(len(vertices)) if earlier&(1<<j) and vertices[j] in graph[vertices[index]])
                value[mask]=value[earlier]+local[index]-correction
                preds=[mask^(1<<j) for j in range(len(vertices)) if mask&(1<<j)]
                chosen=max(preds,key=lambda p:best[p]);parents[mask]=chosen
                best[mask]=min(value[mask],best[chosen])
            assert value[-1]==g
            order=[];mask=size-1
            while mask:
                prev=int(parents[mask]);order.append(vertices[(mask^prev).bit_length()-1]);mask=prev
            order.reverse()
            row.update(worst_best=int(best[-1]),order=order,scores=[gain(order[:i]) for i in range(len(order)+1)])
        rows.append(row)
    assert sum(r['gain'] for r in rows)==data['scores'][-1]-data['scores'][0]
    print('components',len(rows),'nonneutral',[(len(r['nodes']),r['gain'],r.get('worst_best'),r['nodes']) for r in rows if r['gain']])
    print('component size distribution',np.unique([len(r['nodes']) for r in rows],return_counts=True))
    (HERE/'g55_components.json').write_text(json.dumps(sorted(rows,key=lambda r:r['nodes']),separators=(',',':'))+'\n')
if __name__=='__main__':main()
