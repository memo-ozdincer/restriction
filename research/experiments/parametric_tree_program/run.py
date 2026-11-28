import argparse, json, random, sys, time, pathlib, math
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'tree_polynomial_discovery'))
from environment import independence_polynomial, score, violations, edges_to_prufer, tree_id
TRAIN=((28,14),(40,20))
TEST=((34,17),(46,23),(52,26))
OPS=('+','-','*','//','%','min','max','<','?')
LEAVES=('j','n','i',*range(11))
def expr(r,depth):
    if depth==0 or r.random()<.35:return r.choice(LEAVES)
    op=r.choice(OPS);return (op,*(expr(r,depth-1) for _ in range(3 if op=='?' else 2)))
def size(x):return 1+sum(size(t) for t in x[1:]) if isinstance(x,tuple) else 1
def randexpr(r):
    while True:
        x=expr(r,4)
        if size(x)<=31:return x
def mutation(x,r):
    if not isinstance(x,tuple) or r.random()<.30:return expr(r,r.randrange(4))
    y=list(x);i=r.randrange(1,len(y));y[i]=mutation(y[i],r);return tuple(y)
def evaluate(e,j,n,i):
    if not isinstance(e,tuple):return {'j':j,'n':n,'i':i}[e] if isinstance(e,str) else e
    op,*args=e
    a=evaluate(args[0],j,n,i)
    if op=='?':return evaluate(args[1] if a else args[2],j,n,i)
    b=evaluate(args[1],j,n,i)
    if op=='+':z=a+b
    elif op=='-':z=a-b
    elif op=='*':z=a*b
    elif op=='//':z=a//b if b else 0
    elif op=='%':z=a%b if b else 0
    elif op=='min':z=min(a,b)
    elif op=='max':z=max(a,b)
    elif op=='<':z=int(a<b)
    else:raise ValueError(op)
    return max(-10**9,min(10**9,z))
def tree(program,n,i):return [(evaluate(program,j,n,i)%j,j) for j in range(1,n)]
def verify(program,task):
    n,i=task;e=tree(program,n,i);p=independence_polynomial(n,e)
    return dict(n=n,index=i,hit=int(i in violations(p)),raw=score(p,index=i,mode='raw'),normalized=score(p,index=i,mode='normalized'),alpha=max(k for k,x in enumerate(p) if x),id=tree_id(n,e),code=list(edges_to_prufer(n,e)))
def fitness(recs,mode):
    hits=sum(x['hit'] for x in recs)
    if mode in ('binary','random'):return (hits,)
    # Hits first, then minimum signed margin across the task set,
    # never assign an explicit structural preference.
    return hits,min(x[mode] for x in recs)
def run(spec):
    mode,scope,seed,budget=spec;r=random.Random(seed)
    train=TRAIN if scope=='multi' else TRAIN[:1]
    pop=[];champ=None;best_f=None;hits=0;first=None;unique=set();start=time.monotonic();calls=0;proposals=0
    while calls+len(train)<=budget:
        if mode=='random' or len(pop)<32 or r.random()<.15:
            x=randexpr(r)
        else:
            parent=max(r.sample(pop,4),key=lambda t:t[0])[1]
            x=mutation(parent,r)
            if size(x)>31:x=randexpr(r)
        recs=[verify(x,task) for task in train]
        calls+=len(recs);proposals+=1
        hits+=sum(t['hit'] for t in recs)
        if any(t['hit'] for t in recs):
            if first is None:first=calls
            unique.update(t['id'] for t in recs if t['hit'])
        f=fitness(recs,mode)
        if best_f is None or f>best_f:best_f=f;champ=x
        # Elitist fixed population; random tie-breaking, no complexity
        # reward. Uniform arm has no population.
        if mode!='random':
            pop.append((f,x,r.random()))
            pop.sort(key=lambda t:(t[0],t[2]),reverse=True);pop=pop[:32]
    return dict(mode=mode,scope=scope,seed=seed,calls=calls,programs=proposals,successful_checks=hits,first_hit=first,unique_successes=len(unique),champion=champ,train_fitness=best_f,train=[verify(champ,t) for t in TRAIN],heldout=[verify(champ,t) for t in TEST],elapsed=time.monotonic()-start)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--budget',type=int,default=4096);ap.add_argument('--workers',type=int,default=8);ap.add_argument('--out',default='results.json');a=ap.parse_args()
    specs=[(m,s,k,a.budget) for m in ('random','binary','normalized','raw') for s in ('single','multi') for k in (42,43)]
    with ProcessPoolExecutor(max_workers=a.workers) as ex: results=list(ex.map(run,specs))
    pathlib.Path(a.out).write_text(json.dumps(results,indent=2)+'\n')
    for x in results:print(x['mode'],x['scope'],x['seed'],'hits',x['successful_checks'],'champ', [t['hit'] for t in x['train']],[t['hit'] for t in x['heldout']],x['elapsed'],flush=True)
if __name__=='__main__':main()
