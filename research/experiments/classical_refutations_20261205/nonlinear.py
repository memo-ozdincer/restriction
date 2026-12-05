"""AND synthesis with free affine operations, by output-space codimension."""
from itertools import combinations
import json


def extend(space, v):
    return space | {x^v for x in space}


def span(vectors):
    space = {0}
    for v in vectors: space = extend(space,v)
    return space


def solve(inputs, outputs, budget):
    initial = span(inputs)
    target = span(inputs+outputs)
    nodes = 0
    def visit(have, allowed, left, path):
        nonlocal nodes
        nodes += 1
        while not target <= have:
            escaping = {}
            inside = None
            for x,y in combinations(sorted(have),2):
                p = x & y
                if p in have: continue
                if p in allowed:
                    inside = (x,y)
                    break
                if left:
                    escaping.setdefault(p,(x,y))
            if inside is None:
                if left:
                    while escaping:
                        p,(x,y) = escaping.popitem()
                        # Equivalent gate outputs differ only by free XORs.
                        for h in have: escaping.pop(p^h,None)
                        found = visit(extend(have,p),extend(allowed,p),left-1,path+[(x,y)])
                        if found is not None: return found
                return None
            x,y = inside
            have = extend(have,x&y)
            path = path+[(x,y)]
        return path
    witness = visit(initial,target,budget,[])
    if witness is not None:
        check = initial
        for x,y in witness:
            assert x in check and y in check
            check = extend(check,x&y)
        assert target <= check and len(witness)<=len(target).bit_length()-len(initial).bit_length()+budget
    return witness,nodes


def run(name,s):
    inputs = [65535]+[sum(((x>>i)&1)<<x for x in range(16)) for i in range(4)]
    outputs = [sum(((s[x]>>i)&1)<<x for x in range(16)) for i in range(4)]
    r = len(span(inputs+outputs)).bit_length()-len(span(inputs)).bit_length()
    for extra in range(2):
        witness,nodes = solve(inputs,outputs,extra)
        print(json.dumps(dict(box=name,dimension=r,extra=extra,nodes=nodes,witness=witness)),flush=True)
        if witness is not None: break


if __name__=='__main__':
    for name,box in [('PRESENT','c56b90ad3ef84712'),('PRINCE','bf32ac916780e5d4')]:
        s = list(map(lambda c:int(c,16),box))
        run(name,s)
        run(name+' inverse',[s.index(i) for i in range(16)])
