"""Independent shortest-path witness replay and finite-orbit audit."""
import itertools as it, json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'quantum_routing_graphs_20261205'))
from replay import solve
rows={x['index']:x for x in json.load(open('input.json'))}
layouts=list(it.permutations(range(6)));pairs=list(it.combinations(range(6),2))
out=[]
for line in open('random.txt'):
    idx,calls,bad,len_,*seq=map(int,line.split())
    if bad<0:continue
    assert len_==len(seq)
    pairseq=[pairs[k] for k in reversed(seq)]
    l=layouts[bad]
    edges=rows[idx]['edges']
    a,b=[solve(6,edges,pairseq,l,j) for j in (False,True)]
    assert a<b
    # Greedy delete interactions to produce simpler witness, preserving gap.
    while True:
        for i in range(len(pairseq)):
            seq2=pairseq[:i]+pairseq[i+1:]
            aa,bb=[solve(6,edges,seq2,l,j) for j in (False,True)]
            if aa<bb:pairseq=seq2;a,b=aa,bb;break
        else:break
    out.append(dict(index=idx,edges=edges,layout=l,sequence=pairseq,optimal=a,jit=b,generated_length=len_,calls=calls,verified=True))
json.dump(out,open('random_verified.json','w'),indent=2)
print('verified',len(out))
for r in out: print(r['index'],r['generated_length'],len(r['sequence']),r['optimal'],r['jit'])
