"""Frozen MIS constructor, independently checked on DIMACS binary clique inputs."""
from pathlib import Path
import math,json,gzip,hashlib
import numpy as np
from scipy.sparse import csr_matrix
HERE=Path(__file__).resolve().parent
MODEL=HERE.parents[1]/'noise_combinatorial_optimization/sequential_mis/results'
def decode(file,bits,distance):
    data=file.read_bytes(); head,body=data.split(b'\n',1); pre=int(head)
    meta=body[:pre].decode(); binary=body[pre:]
    n=1<<bits; near=np.zeros((n,n),dtype=bool)
    k=0
    for i in range(n):
        size=(i+8)//8
        row=np.unpackbits(np.frombuffer(binary[k:k+size],dtype='u1'))[:i+1]
        near[i,:i+1]=row;k+=size
    assert k==len(binary)
    graph=near|near.T
    distance_lookup=np.array([i.bit_count() for i in range(n)])
    codes=np.arange(n)
    assert np.array_equal(graph,distance_lookup[codes[:,None]^codes]>=distance)
    assert int(graph.sum()/2)==int(next(l for l in meta.splitlines() if l.startswith('p edge')).split()[-1])
    conflict=~(graph|np.eye(n,dtype=bool))
    return csr_matrix(conflict.astype('f')),hashlib.sha256(data).hexdigest()

def rollout(A,x,w,arm,dense=False,normalize=False):
    n=len(x)
    active=np.ones(n,bool)
    path=[]
    while active.any():
        nodes=np.flatnonzero(active)
        B=A[nodes,:][:,nodes]
        d=np.asarray(B.sum(1)).ravel()
        if arm=='min':
            score=np.where(d==d.min(),x[nodes],-np.inf)
        elif arm=='random':
            score=x[nodes]
        elif arm=='lex':
            score=-nodes
        else:
            degree_scale=max(1,d.max()) if normalize else 3
            obs=np.stack([x[nodes],d/degree_scale],axis=-1)
            bx=obs@w['obs']+w['bias']
            h=np.zeros((len(nodes),16),'f')
            if dense:
                M=B.toarray()/np.maximum(1,d[:,None])
            else:
                M=B.multiply((1/np.maximum(1,d))[:,None]).tocsr()
            for _ in range(3):h=np.tanh(h@w['self']+(M@h)@w['near']+bx)
            score=h@w['out']+w['ob'][0]
        a=nodes[np.argmax(score)]
        active[a]=False
        active[A[a].indices]=False
        path.append(int(a))
    return path

def main():
    out=[]
    files={s:MODEL/f'{s}-fixed.json' for s in range(42,46)}
    weights={s:{k:np.array(v,'f') for k,v in json.loads(p.read_text())['weights'].items()} for s,p in files.items()}
    for width in (6,8,10):
        for threshold in (2,4):
            name=f'hamming{width}-{threshold}'
            A,sha=decode(HERE/'dimacs'/f'{name}.clq.b',width,threshold)
            n=A.shape[0]
            rng=np.random.default_rng(29177+width*100+threshold)
            rows=[]
            for j in range(4):
                x=rng.standard_normal(n,dtype='f')
                for arm in (*weights,'min','random','lex'):
                    path=rollout(A,x,weights.get(arm),arm)
                    assert all((i^v).bit_count()>=threshold for t,i in enumerate(path) for v in path[:t])
                    assert all(any((i^v).bit_count()<threshold for v in path) for i in range(n))
                    dense_path=None
                    if arm==42 and j==0:
                        dense_path=rollout(A,x,weights[arm],arm,dense=True)
                    rows.append(dict(arm=arm,draw=j,length=len(path),path=path,dense_path=dense_path))
            print(name,[(k,[r['length'] for r in rows if r['arm']==k]) for k in (*weights,'min','random','lex')],flush=True)
            out.append(dict(name=name,sha256=sha,rows=rows))
    with gzip.GzipFile(HERE/'hamming.json.gz','wb',mtime=0) as f:
        f.write(json.dumps(dict(instances=out,weights={s:hashlib.sha256(p.read_bytes()).hexdigest() for s,p in files.items()}),separators=(',',':')).encode())
if __name__=='__main__':
    main()
