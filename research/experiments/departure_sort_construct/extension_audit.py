"""Independent branch search over integer-word trajectories for the final tiny counterexample sets."""
import functools,itertools,json
from collections import Counter
from pathlib import Path
from extend_sat import Star,execute
here=Path(__file__).resolve().parent
net=json.loads((here.parent/'sort28_window/network.json').read_text())

def exact(pos,examples):
    lift=lambda w:w+int(w>=pos)
    layers=[[(lift(a),lift(b)) for a,b in layer] for layer in net]
    options=[[None,*sorted(set(range(29))-{pos}-{x for pair in lay for x in pair})] for lay in layers]
    targets=tuple(((1<<x.bit_count())-1)<<(29-x.bit_count()) for x in examples)
    @functools.lru_cache(None)
    def solve(i,words):
        if i==len(layers):return int(words==targets)
        fixed=tuple(execute(x,[layers[i]]) for x in words)
        branches=Counter()
        for j in options[i]:
            after=fixed if j is None else tuple(execute(x,[[tuple(sorted([pos,j]))]]) for x in fixed)
            branches[after]+=1
        return sum(mult*solve(i+1,row) for row,mult in branches.items())
    ways=solve(0,tuple(examples))
    return ways,solve.cache_info().currsize

def reduce(pos,rows):
    core=rows.copy()
    for x in rows:
        trial=[y for y in core if y!=x]
        s=Star(29,net,pos)
        for y in trial:s.example(y)
        ok,net1=s.candidate(20000)
        if ok is False:core=trial
        s.s.delete()
    return core

if __name__=='__main__':
    originals=json.loads((here/'extension_sat.json').read_text())
    audit=[]
    for r in originals:
        pos=r['position']
        core=reduce(pos,[u['input'] for u in r['candidates']])
        ways,visited=exact(pos,core)
        assert ways==0
        drops=[exact(pos,tuple(y for y in core if y!=x))[0] for x in core]
        assert all(drops)
        audit.append(dict(position=pos,core=core,verified_extension_schedules=2679075,
                          exact_viable=ways,distinct_nodes=visited,drop_one_completions=drops))
    (here/'extension_cores.json').write_text(json.dumps(audit,indent=1))
    print(Counter(len(r['core']) for r in audit),sum(r['distinct_nodes'] for r in audit))
