import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'quantum_routing_graphs_20261205'))
from replay import solve
from disjoint import formula,words

def disjoint_oracle(n,k):
    edges=[(i,i+1) for i in range(n-1)];count=0
    for w in words(n,k):
        seq=[tuple(i for i,x in enumerate(w) if x==j) for j in range(1,k+1)]
        o,j=formula(w,k)
        actual=[solve(n,edges,seq,tuple(range(n)),jit) for jit in (False,True)]
        assert [o,j]==actual,(n,w,o,j,actual)
        count+=1
    return dict(n=n,k=k,count=count)

def other_replay(path):
    out=[]
    rows=list(json.loads(x) for x in open(path))
    for n in sorted({r['n'] for r in rows}):
        r=[x for x in rows if x['n']==n and 'seq' in x][-1]
        edges=[(i,i+1) for i in range(n-1)]
        actual=[solve(n,edges,r['seq'],r['layout'],jit) for jit in (False,True)]
        assert actual[1]==r['jit']
        if 'opt' in r:assert actual[0]==r['opt']
        out.append(dict(**r,independent_opt=actual[0],independent_jit=actual[1],independent_ratio=actual[1]/actual[0]))
    return out

if __name__=='__main__':
    doc={}
    doc['disjoint']=[disjoint_oracle(n,k) for n in range(2,7) for k in range(1,n//2+1)]
    doc['beam']=other_replay('beam.jsonl')
    doc['target_beam']=other_replay('target_beam.jsonl')
    print(json.dumps(doc,indent=2))
