"""Generate disjoint structural register programs and matched single-edit pairs."""
import itertools
import json
import random
from collections import Counter
from pathlib import Path

DEMO = ">>> p = 2\n>>> q = 4\n>>> r = 3\n>>> print(p, q, r)\n2 4 3\n>>> print(q + 1)\n5\n>>> print(r)\n3\n"
COMMENT = "# End of assignments.\n"
NAMES = ('x','y','z')

def draw(rng,n):
    origin=rng.randrange(3)
    ops=[]
    for _ in range(n):
        dst=rng.randrange(3)
        copy=rng.random()<.70
        value=rng.choice([i for i in range(3) if i!=dst]) if copy else rng.randrange(1,8)
        ops.append((dst,copy,value))
    key=min((p[origin],tuple((p[d],int(c),p[v] if c else 0) for d,c,v in ops))
            for p in itertools.permutations(range(3)))
    init=rng.sample(range(1,8),3)
    alt=init.copy()
    alt[origin]=rng.choice([v for v in range(1,8) if v not in init])
    states=[]
    programs=[]
    for initial in [init,alt]:
        state=initial.copy()
        lines=[f'{a} = {v}' for a,v in zip(NAMES,state)]
        for d,c,v in ops:
            lines.append(f'{NAMES[d]} = {NAMES[v] if c else v}')
            state[d]=state[v] if c else v
        verified={}
        exec('\n'.join(lines),{'__builtins__':{}},verified)
        assert [verified[a] for a in NAMES]==state
        states.append(state)
        programs.append(lines)
    changed=[i for i in range(3) if states[0][i]!=states[1][i]]
    if changed and origin not in changed:
        return dict(family=str(key),origin=origin,size=n,programs=programs,states=states,changed=changed)

def generate():
    rng=random.Random(120301)
    seen=set()
    splits={}
    # Two-operation structural classes are scarce. Allocate the test/dev sets
    # first; sample train sizes at random and allow more complex structures.
    for name,counts in [('test',[3]*6+[4]*10+[5]*5+[6]*5),('dev',[3]*2+[4]*4),
                        ('train',[None]*384)]:
        rows=[]
        for i,size in enumerate(counts):
            for _ in range(100000):
                row=draw(rng,size or rng.choice([2,3,4,4]))
                if row and row['family'] not in seen:
                    break
            else:
                raise RuntimeError('insufficient distinct structural families')
            if name!='train':
                seen.add(row['family'])
            rows.append(dict(id=i,**row))
        splits[name]=rows
    return splits

def prompt(case,version,var,add):
    src=''.join('>>> '+s+'\n' for s in case['programs'][version])
    q='>>> print('+NAMES[var]+(f' + {add}' if add else '')+')\n'
    return DEMO,src,COMMENT,q

if __name__=='__main__':
    p=Path(__file__).parent
    data=generate()
    for name,rows in data.items():
        (p/f'{name}.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')
        print(name,Counter(r['size'] for r in rows))
