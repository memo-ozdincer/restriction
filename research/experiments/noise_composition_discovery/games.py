import functools,hashlib,json
from pathlib import Path
import numpy as np
import run
def lines(N,K):
    return [tuple((r+i*dr)*N+c+i*dc for i in range(K)) for r in range(N) for c in range(N) for dr,dc in ((0,1),(1,0),(1,1),(1,-1)) if 0<=r+(K-1)*dr<N and 0<=c+(K-1)*dc<N]
def game(kind):
    N,K,gravity=(3,3,False) if kind=='ttt' else (4,3,True);ls=lines(N,K)
    def terminal(b):
        for line in ls:
            if b[line[0]] and all(b[j]==b[line[0]] for j in line):return 2 if b[line[0]]==1 else 0
        return 1 if all(b) else None
    def moves(b):
        return [i for i in range(N*N) if not b[i] and (not gravity or i//N==N-1 or b[i+N])]
    def play(b,i,p):
        return b[:i]+(p,)+b[i+1:]
    @functools.lru_cache(None)
    def solve(b,p):
        q=terminal(b)
        if q is not None:return q
        return (max if p==1 else min)(solve(play(b,i,p),3-p) for i in moves(b))
    def expression(b,p):
        q=terminal(b)
        if q is not None:return q
        children=[expression(play(b,i,p),3-p) for i in moves(b)]
        def reduce(cs):
            if len(cs)==1:return cs[0]
            j=len(cs)//2;return (p==1,reduce(cs[:j]),reduce(cs[j:]))
        return reduce(children)
    return N,terminal,moves,play,solve,expression
def bank(kind,n,seed):
    N,terminal,moves,play,solve,expr=game(kind);rng=np.random.default_rng(seed);seen=set();rows=[];need=[n//3]*3
    for attempt in range(100000):
        if not any(need):break
        b=(0,)*(N*N);p=1
        target=int(rng.integers(3,7) if kind=='ttt' else rng.integers(9,13))
        for j in range(target):
            if terminal(b) is not None:break
            i=int(rng.choice(moves(b)));b=play(b,i,p);p=3-p
        if terminal(b) is not None or b in seen:continue
        y=solve(b,p)
        if not need[y]:continue
        e=expr(b,p);nodes=[];features=[]
        def build(e):
            i=len(nodes);nodes.append((-1,-1));features.append(np.zeros(5,'f'))
            if isinstance(e,int):features[i][e]=1
            else:
                k,a,b=e;features[i][3+int(k)]=1;nodes[i]=(build(a),build(b))
            return i
        build(e);ch=np.array(nodes);x=np.array(features)[None,:,:]
        def check(i):
            a,b=ch[i]
            return int(x[0,i,:3].argmax()) if a<0 else (max if x[0,i,4] else min)(check(a),check(b))
        assert check(0)==y
        rows.append((b,p,ch,x,y));seen.add(b);need[y]-=1
    assert not any(need),need
    return rows
def main():
    root=Path(__file__).resolve().parent;banks={k:bank(k,48,331+i) for i,k in enumerate(('ttt','connect3'))};meta={}
    for k,rows in banks.items():
        h=hashlib.sha256()
        for b,p,ch,x,y in rows:h.update(bytes(b)+bytes([p,y])+ch.tobytes()+x.tobytes())
        meta[k]=dict(sha256=h.hexdigest(),n=len(rows),min_nodes=min(len(r[2]) for r in rows),max_nodes=max(len(r[2]) for r in rows),max_depth=max(run.depth(r[2]) for r in rows),positions=[dict(board=b,turn=p,value=y,nodes=len(ch)) for b,p,ch,x,y in rows])
    results=[]
    for f in sorted((root/'results').glob('minimax-*.json')):
        r=json.loads(f.read_text());w={k:np.array(v,'f') for k,v in r['weights'].items()};ev={}
        for k,rows in banks.items():
            for mult in (2,4):
                probs=[];y=[];cost=0
                for b,pl,ch,x,v in rows:
                    T=max(6,mult*(run.depth(ch)+1));p,_=run.forward(w,x,ch,T);probs.extend(p);y.append(v);cost+=len(ch)*T
                p=np.array(probs);y=np.array(y);ev[f'{k}-{mult}D']=dict(exact=float(p[np.arange(len(y)),y].mean()),greedy=int((p.argmax(1)==y).sum()),n=len(y),node_ticks=cost)
        results.append(dict(seed=r['seed'],mode=r['mode'],eval=ev));print(r['seed'],r['mode'],ev,flush=True)
    (root/'games.json').write_text(json.dumps(dict(meta=meta,results=results),indent=2)+'\n')
if __name__=='__main__':main()
