import gzip
import json
import os
from pathlib import Path
import subprocess
import tempfile
from retime import HERE, OLD, target, Retime
import prepare, adjudicate
from reduce import pack
from probe import execute

def encode(n,network):
    return f'{n} {len(network)}\n'+''.join(str(len(layer))+' '+ ' '.join(f'{a} {b}' for a,b in layer)+'\n' for layer in network)

def exhaustive(exe,n,network):
    with tempfile.NamedTemporaryFile(mode='w') as f:
        f.write(encode(n,network))
        f.flush()
        subprocess.run([exe,f.name,'1'],check=True)

def exhaustive_small():
    # All fixed core retimings, fresh-wire partners, and both free orientations.
    import itertools
    tiny=[[(0,1)],[(1,2)],[]]
    for rank,cap,directional in itertools.product(range(4),range(3),[False,True]):
        schedules=[(a,b) for a in range(3) for b in range(a+1,3)]
        brute=False
        for times in schedules:
            L=[[] for _ in range(3)]
            for t,edge in zip(times,[(0,1),(1,2)]):
                L[t].append(tuple(i+(i>=rank) for i in edge))
            options=[]
            for layer in L:
                free=set(range(4))-{rank}-{v for e in layer for v in e}
                opts=[None]
                for v in free:
                    pair=tuple(sorted((rank,v)))
                    opts.append(pair)
                    if directional:opts.append(pair[::-1])
                options.append(opts)
            for path in itertools.product(*options):
                if sum(v is not None for v in path)>cap:continue
                net=[edges+([p] if p else []) for p,edges in zip(path,L)]
                if all(execute(x,net)==((1<<x.bit_count())-1)<<(4-x.bit_count()) for x in range(16)):
                    brute=True;break
            if brute:break
        solver=Retime(4,tiny,rank,cap,directional=directional)
        for x in range(16):solver.observe(x)
        assert solver.solve(100000)[0]==brute
        solver.s.delete()
    # A deliberately attainable three-channel extension tests the positive side too.
    solver=Retime(3,[[(0,1)],[],[]],2,3)
    for i in range(8):solver.observe(i)
    assert solver.solve(100000)[0] is True
    solver.s.delete()

def main():
    exhaustive_small()
    r=next(r for r in json.loads(gzip.decompress((HERE/'broad.json.gz').read_bytes())) if r['moved']==1)
    net=r['solution']
    original=json.loads((OLD.parent/'sort28_window'/'network.json').read_text())
    normalized=lambda n:pack(28,[e for layer in n for e in layer])
    core=target()
    with tempfile.TemporaryDirectory() as tmp:
        verifier=f'{tmp}/verify'
        subprocess.run(['c++','-O3','-std=c++17',str(OLD.parent/'moonshot_council_20261203/optimization_pilot/verify_network.cpp'),'-o',verifier],check=True)
        exhaustive(verifier,28,net)
        # Restore the moved gate to its former time and remove any now-colliding contact.
        # Save actual timing and contact port so the rescue may be inspected directly.
        oldsets=list(map(lambda l:set(map(tuple,l)),core))
        newsets=[{(i-1,j-1) for i,j in layer if 0 not in (i,j)} for layer in net]
        changes=[dict(layer=t+1,removed=sorted(a-b),added=sorted(b-a)) for t,(a,b) in enumerate(zip(oldsets,newsets)) if a!=b]
        summary=dict(verified_inputs=2**28,rank=r['rank'],changes=changes,
                     contacts=[[t+1,e] for t,l in enumerate(net) for e in l if 0 in e],
                     same_named_gate_DAG=normalized(net)==normalized(original),network=net)
        (HERE/'witness.json').write_text(json.dumps(summary,indent=1)+'\n')
        prepare.here=adjudicate.here=HERE
        prepare.data(28,net,'rescue')
        screener=f'{tmp}/swaps'
        subprocess.run(['c++','-O3','-std=c++17',str(OLD/'swaps.cpp'),'-o',screener],check=True)
        with (HERE/'rescue.in').open('rb') as f:
            table=subprocess.check_output([screener],stdin=f)
        (HERE/'rescue.edits.gz').write_bytes(gzip.compress(table,mtime=0))
        winners=adjudicate.go('rescue')
        for w in winners:exhaustive(verifier,28,w['network'])
        print(changes,summary['contacts'],summary['same_named_gate_DAG'])
if __name__=='__main__':main()
