"""Reconstruct schedules by single-layer relays; independently check positives/negatives."""
import gzip
import json
from multiprocessing import get_context
from pathlib import Path
import subprocess
import tempfile
from retime import HERE,OLD,target
from witness import exhaustive
from verify import feasible

def schedules():
    core=target()
    gates=[tuple(e) for layer in core for e in layer]
    start=tuple(t for t,layer in enumerate(core) for e in layer)
    visited={start}
    queue=[start]
    while queue:
        times=queue.pop()
        occupied=[set() for _ in core]
        for edge,t in zip(gates,times):occupied[t].update(edge)
        for i,(a,b) in enumerate(gates):
            for t in (times[i]-1,times[i]+1):
                if 0<=t<len(core) and not {a,b}&occupied[t]:
                    new=times[:i]+(t,)+times[i+1:]
                    if new not in visited:
                        visited.add(new);queue.append(new)
    return gates,sorted(visited)

def verify_case(args):
    net,coverage,inputs,exe=args
    if coverage is None:
        assert feasible(net,0,inputs,7) is False
        return 'excluded'
    expanded=[[(a+1,b+1) for a,b in layer] for layer in net]
    for t,edge in coverage:expanded[t].append(edge)
    assert sum(map(len,expanded))==159
    exhaustive(exe,28,expanded)
    return 'exhaustive'

if __name__=='__main__':
    census=json.loads(gzip.decompress((HERE/'schedules.json.gz').read_bytes()))
    data={tuple(row['times']):row['witness'] for row in census['schedules']}
    inputs=census['inputs']
    gates,orders=schedules()
    varying=[i for i in range(len(gates)) if len({t[i] for t in orders})>1]
    assert [list(gates[i]) for i in varying]==census['gates']
    assert {tuple(t[i] for i in varying) for t in orders}==set(data)
    # Use the scheduled variable occurrences, since the same pair of wires
    # is also compared by a different (fixed) gate earlier in the circuit.
    g1,g2=(next(i for i in varying if gates[i]==e) for e in [(0,3),(0,1)])
    with tempfile.TemporaryDirectory() as tmp:
        exe=str(Path(tmp)/'verify')
        subprocess.run(['c++','-O3','-std=c++17',str(OLD.parent/'moonshot_council_20261203/optimization_pilot/verify_network.cpp'),'-o',exe],check=True)
        tasks=[]
        for order in orders:
            coverage=data[tuple(order[i] for i in varying)]
            assert (coverage is not None)==(order[g2]-order[g1]>=2)
            net=[[] for _ in range(13)]
            for e,t in zip(gates,order):net[t].append(e)
            tasks.append((net,coverage,inputs,exe))
        with get_context('fork').Pool(3) as pool:results=list(pool.imap(verify_case,tasks))
    report=dict(legal=len(orders),exhaustively_verified=results.count('exhaustive'),
                inputs_per_winner=2**28,independently_excluded=results.count('excluded'),
                counterexample_inputs=inputs,gap_iff=True)
    (HERE/'audit.json').write_text(json.dumps(report,indent=1)+'\n')
    print(report)
