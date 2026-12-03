import gzip,json,sys,subprocess,time
from pathlib import Path
from prepare import data
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'sort28_window'))
from probe import counterexample,execute

def read(tag):
    lines=(here/f'{tag}.in').read_text().splitlines()
    n,d=map(int,lines[0].split())
    net=[]
    for row in lines[1:1+d]:
        vals=list(map(int,row.split()));net.append([list(p) for p in zip(vals[1::2],vals[2::2])])
    pool=list(map(int,lines[-1].split()))
    return n,net,pool

def go(tag):
    n,net,pool=read(tag)
    gates=[(t,e) for t,l in enumerate(net) for e in l]
    accepted=[]; extra=[]; after1=0; initial=0; filtered=0; residual=0
    singles=[]; shortlist=[]
    start=time.monotonic()
    for i,(t,e) in enumerate(gates):
        mod=[l.copy() for l in net];mod[t].remove(e)
        x=counterexample(n,mod)
        if x is None:accepted.append(dict(deletions=[i],addition=None,network=mod))
        singles.append(x)
    for row in gzip.open(here/f'{tag}.edits.gz','rt'):
        left,right=row.split(':')
        i,j,count,*w=map(int,left.split())
        initial+=count
        for spec in right.split():
            t,a,b=map(int,spec.split(','))
            mod=[l.copy() for l in net]
            for k in [i,j]:
                old,edge=gates[k]
                mod[old].remove(edge)
            mod[t].append([a,b])
            after1+=1
            hit=next((x for x in extra if execute(x,mod)!=((1<<x.bit_count())-1)<<(n-x.bit_count())),None)
            if hit is None:
                x=counterexample(n,mod)
                if x is None:accepted.append(dict(deletions=[i,j],addition=[t,a,b],network=mod))
                else:extra.append(x);shortlist.append([i,j,t,a,b,x])
            else: filtered+=1
    result=dict(tag=tag,n=n,initial=initial,single_failures=singles,after_static=after1,
       extra=extra,eliminated_by_shared_examples=filtered,sat_failures=shortlist,accepted=accepted,seconds=time.monotonic()-start)
    (here/f'{tag}.result.json').write_text(json.dumps(result))
    print(tag,initial,after1,len(extra),len(accepted),flush=True)
    return accepted

if __name__=='__main__':
    for n in (28,27,26,25):
        tag=str(n)
        for depth in range(5):
            winners=go(tag)
            if n not in [25,26] or not winners or depth==4:break
            tag=f'{n}d{depth+1}'
            data(n,winners[0]['network'],tag)
            with (here/f'{tag}.in').open('rb') as fin,gzip.open(here/f'{tag}.edits.gz','wb') as f:
                out=subprocess.check_output(['/tmp/rrl-construction-swaps'],stdin=fin);f.write(out)
