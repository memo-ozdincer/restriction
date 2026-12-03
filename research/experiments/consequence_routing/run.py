"""Exact SWAP routing on ordered published two-qubit interaction streams."""
import argparse
import gzip
import hashlib
import itertools
import json
import re
import subprocess
import time
from functools import lru_cache
from pathlib import Path

import numpy as np
import qiskit
from qiskit import QuantumCircuit, qasm2, transpile
from qiskit.transpiler import CouplingMap, PassManager
from qiskit.transpiler.passes import SabreSwap


@lru_cache(None)
def layout_graph(n):
    layouts = list(itertools.permutations(range(n)))
    index = {p: i for i, p in enumerate(layouts)}
    adjacent = [[index[p[:k] + (p[k+1], p[k]) + p[k+2:]] for k in range(n-1)]
                for p in layouts]
    return np.argsort(np.asarray(layouts), axis=1), np.asarray(adjacent)


def exact(n, pairs, freedom):
    pos, neighbors = layout_graph(n)
    costs = np.zeros(len(pos), dtype=np.int32)
    rows = []
    for a, b in reversed(pairs):
        dist = abs(pos[:, a] - pos[:, b])
        legal = dist == 1
        value = np.where(legal, costs, 10**7)
        for _ in range(n*(n-1)//2):
            candidate = value[neighbors] + 1
            if freedom == 'jit':
                candidate = np.where(dist[neighbors] < dist[:, None], candidate, 10**7)
            trial = np.minimum(value, candidate.min(axis=1))
            if np.array_equal(trial, value):
                break
            value = trial
        rows.append((value, costs, dist))
        costs = value
    loc = 0
    path = []
    for value, terminal, dist in reversed(rows):
        while dist[loc] != 1 or value[loc] != terminal[loc]:
            edges = np.flatnonzero(value[neighbors[loc]] + 1 == value[loc])
            if freedom == 'jit':
                edges = [k for k in edges if dist[neighbors[loc,k]] < dist[loc]]
            k = int(edges[0])
            path.append(k)
            loc = neighbors[loc,k]
        path.append('gate')
    return int(costs[0]), path


def replay(n, pairs, path):
    line = list(range(n))
    used = 0
    swaps = 0
    for item in path:
        if item == 'gate':
            a,b = pairs[used]
            assert abs(line.index(a) - line.index(b)) == 1
            used += 1
        else:
            assert 0 <= item < n-1
            line[item], line[item+1] = line[item+1], line[item]
            swaps += 1
    assert used == len(pairs)
    return swaps


def parse(source):
    circuit = qasm2.load(str(source), custom_instructions=qasm2.LEGACY_CUSTOM_INSTRUCTIONS)
    pairs = []
    measured = False
    for ins in circuit.data:
        name = ins.operation.name
        if name == 'barrier':
            continue
        if name == 'measure':
            measured = True
            continue
        if measured or name in ('if_else', 'reset') or ins.clbits:
            raise ValueError('mid-circuit readout or control')
        wires = [circuit.find_bit(q).index for q in ins.qubits]
        if len(wires) == 1:
            continue
        tmp = QuantumCircuit(len(wires))
        tmp.append(ins.operation, range(len(wires)))
        sub = transpile(tmp, basis_gates=['u','cx'], optimization_level=0)
        for op in sub.data:
            if op.operation.name == 'cx':
                pairs.append(tuple(wires[sub.find_bit(q).index] for q in op.qubits))
    return circuit.num_qubits, pairs


def sabre(n, pairs):
    qc = QuantumCircuit(n)
    for a,b in pairs:
        qc.cx(a,b)
        qc.barrier()
    scores = []
    for seed in range(8):
        routed = PassManager(SabreSwap(CouplingMap.from_line(n),
                            heuristic='decay', seed=seed, trials=1)).run(qc)
        path = []
        line = list(range(n))
        for op in routed.data:
            wires = [routed.find_bit(q).index for q in op.qubits]
            if op.operation.name == 'swap':
                a,b = wires
                assert abs(a-b)==1
                path.append(min(a,b))
                line[a],line[b] = line[b],line[a]
            elif op.operation.name == 'cx':
                assert tuple(line[x] for x in wires) == pairs[len([v for v in path if v=='gate'])]
                path.append('gate')
        scores.append(replay(n,pairs,path))
    return scores


def main(root, dest):
    rows = []
    for path in sorted((root/'small').glob('*/*.qasm')):
        if path.stem != path.parent.name or not re.search(r'_n[3-6]$',path.stem):
            continue
        row = dict(name=path.stem, sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        rows.append(row)
        try:
            n, pairs = parse(path)
        except Exception as e:
            row['excluded'] = str(e)
            continue
        row.update(width=n, interactions=pairs)
        for mode in ['jit','free']:
            start = time.perf_counter()
            count, witness = exact(n, pairs, mode)
            assert count == replay(n,pairs,witness)
            row[mode] = dict(swaps=count,events=witness,seconds=time.perf_counter()-start)
        start = time.perf_counter()
        row['sabre'] = sabre(n,pairs)
        row['sabre_seconds'] = time.perf_counter()-start
        print(path.stem,len(pairs),row['jit']['swaps'],count,min(row['sabre']),flush=True)
    result = dict(rows=rows,qiskit=qiskit.__version__,numpy=np.__version__,
                  benchmark_revision=subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip())
    with gzip.open(dest,'wt') as f:
        json.dump(result,f)


if __name__ == '__main__':
    p=argparse.ArgumentParser()
    p.add_argument('root',type=Path)
    p.add_argument('output',type=Path)
    args=p.parse_args()
    main(args.root,args.output)
