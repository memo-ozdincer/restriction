import collections,concurrent.futures,gzip,itertools,json,subprocess,time
from pathlib import Path
from pysat.solvers import Solver
from pysat.card import CardEnc,EncType

base=Path(__file__).resolve().parent
hist=base.parent/'open_code_departure'
ref=[int(x,16) for x in (hist/'published31.txt').read_text().splitlines()[1:]]

def prepare(code,mobile):
    text='$BASE=16\n'+'\n'.join(format(v,'X') for v in code)
    raw=subprocess.check_output(['/tmp/rrl-code-frontier',*map(str,sorted(mobile))],input=text.encode())
    inside=[];outside=[]
    for line in raw.splitlines():
        w,b=map(int,line.split())
        if b<0:inside.append(w)
        elif w!=code[b]:outside.append((w,b))
    return inside,outside

def solve(code,structural=False):
    start=time.monotonic();mobile=set();steps=[]
    while True:
        inside,outside=prepare(code,mobile)
        step=dict(mobile=sorted(mobile),inside=len(inside),outside=len(outside))
        steps.append(step)
        if len(inside)>4000:
            return dict(status='pool cutoff',steps=steps,seconds=time.monotonic()-start)
        if structural:
            new={b for w,b in outside}
        else:
            conflicts=[[-i-1,-j-1] for i,w in enumerate(inside) for j,v in enumerate(inside[:i]) if (w&v).bit_count()>=3]
            cardinality=CardEnc.atleast(list(range(1,len(inside)+1)),len(mobile),encoding=EncType.totalizer).clauses if mobile else []
            new=set();calls=collections.Counter()
            with Solver(name='g4',bootstrap_with=conflicts+cardinality) as sat:
                for w,b in outside:
                    if b in new:continue
                    avoid=[-i-1 for i,v in enumerate(inside) if (w&v).bit_count()>=3]
                    sat.conf_budget(250000);result=sat.solve_limited(assumptions=avoid)
                    calls[str(result)]+=1
                    if result is not False:new.add(b)
            step['calls']=dict(calls)
        step['release']=sorted(new)
        if new:mobile|=new;continue
        if structural:
            return dict(status='converged',steps=steps,seconds=time.monotonic()-start)
        target=CardEnc.atleast(list(range(1,len(inside)+1)),len(mobile)+1,encoding=EncType.totalizer).clauses if len(inside)>len(mobile) else [[]]
        with Solver(name='g4',bootstrap_with=conflicts+target) as sat:
            sat.conf_budget(250000);result=sat.solve_limited()
            witness=sorted((set(code)-{code[i] for i in mobile})|{w for i,w in enumerate(inside) if i+1 in set(sat.get_model() or [])}) if result else []
        if witness:
            assert len(witness)>=160 and all((a^b).bit_count()>=8 for a,b in itertools.combinations(witness,2))
        return dict(status=str(result),steps=steps,witness=witness,seconds=time.monotonic()-start)
def allroots():
    rootlist=[ref]
    for r in json.loads((hist/'audit.json').read_text())['new_rows']:
        rootlist.append(sorted(set(ref)-{ref[r['i']],ref[r['j']]}|{r['a'],r['b']}))
    return rootlist
if __name__=='__main__':
    with open(base/'invariants.jsonl','w') as f:
        for i,code in enumerate(allroots()):
            for structural in (False,True):
                r=solve(code,structural)
                r.update(seed=i-1,structural=structural)
                print(json.dumps(r),file=f,flush=True)
                print(i,structural,r['status'],len(r['steps'][-1]['mobile']),round(r['seconds'],2),flush=True)
