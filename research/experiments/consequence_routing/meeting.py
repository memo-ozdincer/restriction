"""Route each interacting pair to a near-term-optimal meeting place on a line."""
import argparse
import gzip
import hashlib
import json
import re
import time
from functools import lru_cache
from pathlib import Path

from qiskit import QuantumCircuit, qasm2, transpile
from qiskit.transpiler import CouplingMap, PassManager
from qiskit.transpiler.passes import SabreSwap

from run import parse, replay


def meeting(line, pair):
    a,b = sorted(line.index(x) for x in pair)
    if b == a+1:
        yield line, ()
        return
    for site in range(a,b):
        steps = (*range(a,site), *range(b-1,site,-1))
        new = list(line)
        for k in steps:
            new[k],new[k+1] = new[k+1],new[k]
        yield tuple(new),steps


def plan(n, pairs, horizon):
    @lru_cache(maxsize=4096)
    def score(line, upcoming):
        if not upcoming:
            return 0
        return min(len(steps)+score(end,upcoming[1:]) for end,steps in meeting(line,upcoming[0]))
    line = tuple(range(n))
    route = []
    for i,pair in enumerate(pairs):
        upcoming = tuple(pairs[i+1:i+horizon])
        end,steps = min(meeting(line,pair),
                        key=lambda move: (len(move[1])+score(move[0],upcoming),move[1]))
        route.extend(steps)
        route.append('gate')
        line = end
    score.cache_clear()
    return dict(cost=replay(n,pairs,route),events=route)


def deploy(qasm,n):
    original = qasm2.load(str(qasm),custom_instructions=qasm2.LEGACY_CUSTOM_INSTRUCTIONS)
    circuit = QuantumCircuit(n)
    for ins in original.data:
        if ins.operation.name in ('measure','barrier'):
            continue
        wires = [original.find_bit(q).index for q in ins.qubits]
        small = QuantumCircuit(len(wires))
        small.append(ins.operation,range(len(wires)))
        expanded = transpile(small,basis_gates=['u','cx'],optimization_level=0)
        circuit.compose(expanded,wires,inplace=True)
    def ledger(qc, track_swaps):
        histories = [[] for _ in range(n)]
        line = list(range(n))
        for op in qc.data:
            physical = [qc.find_bit(q).index for q in op.qubits]
            a = physical[0]
            if track_swaps and op.operation.name=='swap':
                b = physical[1]
                assert abs(a-b)==1
                line[a],line[b] = line[b],line[a]
                continue
            if track_swaps and len(physical)==2:
                assert abs(a-physical[1]) == 1
            logical = tuple(line[i] for i in physical)
            event = (op.operation.name,logical,tuple(op.operation.params))
            for wire in logical:
                histories[wire].append(event)
        return histories
    expected = ledger(circuit,False)
    costs = []
    start = time.perf_counter()
    for seed in range(8):
        out = PassManager(SabreSwap(CouplingMap.from_line(n),heuristic='decay',
                                    trials=1,seed=seed)).run(circuit)
        assert ledger(out,True)==expected
        costs.append(out.count_ops().get('swap',0))
    return costs,time.perf_counter()-start


def main(root,out):
    rows = []
    for path in sorted((root/'small').glob('*/*.qasm')):
        if path.parent.name != path.stem or not re.search(r'_n(\d+)$',path.stem):
            continue
        n = int(path.stem.rsplit('_n',1)[1])
        if not 3<=n<=12:
            continue
        row = dict(name=path.stem,width=n,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        rows.append(row)
        try:
            n,pairs = parse(path)
        except Exception as exc:
            row['excluded'] = str(exc)
            continue
        if len(pairs)>10000:
            row['excluded'] = 'exceeds 10000 two-qubit interactions'
            continue
        row['interactions']=pairs
        for h in (1,4):
            t = time.perf_counter()
            result = plan(n,pairs,h)
            result['seconds'] = time.perf_counter()-t
            row['h'+str(h)] = result
        row['sabre'],row['sabre_seconds'] = deploy(path,n)
        print(path.stem,row['h1']['cost'],row['h4']['cost'],min(row['sabre']),flush=True)
    with gzip.open(out,'wt') as f:
        json.dump(rows,f)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('root',type=Path)
    p.add_argument('out',type=Path)
    args=p.parse_args()
    main(args.root,args.out)
