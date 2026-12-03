from pathlib import Path
import json
import random
import hashlib

HERE=Path(__file__).resolve().parent
NAMES='xyz'
SEED=1230319

def execute(initial,ops):
    # Each value carries the full, time-ordered defining line chain.
    values=[(v,[-3+i]) for i,v in enumerate(initial)]
    for step,(d,copy,s) in enumerate(ops):
        prev,path=values[s] if copy else (s,[])
        values[d]=(prev,path+[step])
    return values

def source(initial,ops):
    return [f'{k} = {v}' for k,v in zip(NAMES,initial)]+[f'{NAMES[d]} = {NAMES[s] if copy else s}' for d,copy,s in ops]

def variants(initial,tail,bind,target):
    dest,left,right=bind
    answers=[]
    states=[]
    programs=[]
    chains=[]
    for src in (left,right):
        ops=[(dest,True,src)]+tail
        trace=execute(initial,ops)
        programs.append(source(initial,ops))
        vals=[v for v,_ in trace]
        states.append(vals);answers.append(vals[target]);chains.append(trace[target][1])
    return dict(programs=programs,states=states,answers=answers,chains=chains)

def choose(rng,n,deep,initial,bind,target):
    dest,left,right=bind
    for _ in range(400000):
        tail=[]
        for step in range(1,n):
            d=rng.randrange(3)
            copy=rng.random()<.88
            s=rng.choice([k for k in range(3) if k!=d]) if copy else rng.randint(1,7)
            tail.append((d,copy,s))
        live=variants(initial,tail,bind,target)
        a,b=live['answers']
        if a==b or live['states'][0][dest]!=live['states'][1][dest]:
            continue
        chains=live['chains']
        if not all(0 in c for c in chains):
            continue
        after=len(chains[0])-1-chains[0].index(0)
        if (deep and after<(4 if n==8 else 6)) or (not deep and after>1):
            continue
        # A single late substitution on the live lineage must erase dependence.
        indices=[k for k in chains[0] if k>=n//2 and tail[k-1][1]]
        rng.shuffle(indices)
        for k in indices:
            d,_,s=tail[k-1]
            alt=next(x for x in range(3) if x not in (d,s))
            other=tail.copy();other[k-1]=(d,True,alt)
            dead=variants(initial,other,bind,target)
            if dead['answers'][0]==dead['answers'][1] and all(0 not in p for p in dead['chains']):
                return dict(live=live,dead=dead,after=after,wipe_line=k,tail=tail)
    raise RuntimeError((n,deep,initial,bind,target))

def main():
    rng=random.Random(SEED)
    output=[]
    for n in (8,12):
        for family in range(12):
            names=list(range(3));rng.shuffle(names)
            bind=tuple(names)
            initial=rng.sample(range(1,8),3)
            target=rng.choice(names[1:])
            output.append(dict(id=len(output),n=n,initial=initial,bind=bind,target=target,
                short=choose(rng,n,False,initial,bind,target),deep=choose(rng,n,True,initial,bind,target)))
    f=HERE/'cases.json';f.write_text(json.dumps(output,separators=(',',':'))+'\n')
    print(hashlib.sha256(f.read_bytes()).hexdigest(),len(output))

if __name__=='__main__':
    main()
