import collections,json
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent
md=['# Minimax and set fixed-point semantic transfer','','Each cell aggregates three frozen policies on the same bank; therefore counts are policy/instance pairs, not independent instances. Inputs contain the complete computation graph and terminal leaf values. No retraining.','',
'| Domain | Size | Ordinary exact outputs | Noise exact outputs | Ordinary exact all | Noise exact all | Ordinary optimal moves | Noise optimal moves |','|---|---:|---:|---:|---:|---:|---:|---:|']
g=collections.defaultdict(list)
for f in (R/'results').glob('*.json'):
 r=json.loads(f.read_text());g[r['spec'],r['mode']].append(r)
for i in sorted({j for j,m in g}):
 a,b=g[i,'fixed'],g[i,'noise30'];z=a[0]
 A,B=[[v for r in rs for v in r['rows']] for rs in (a,b)]
 def counts(rs):return f'{sum(r["greedy"] for r in rs)}/{sum(r["n"] for r in rs)}'
 def all_(rs):return f'{sum(r["all"] for r in rs)}/{len(rs)}'
 def moves(rs):return f'{sum(r["optimal_move"] for r in rs)}/{len(rs)}' if 'optimal_move'in rs[0] else '—'
 md.append(f'| {z["kind"]} | {z["size"]} | {counts(A)} | {counts(B)} | {all_(A)} | {all_(B)} | {moves(A)} | {moves(B)} |')
md+=['','## Matched logical formulas and fixed horizon closures','','| Domain | Size | Ordinary exact all | Noise exact all | Ordinary stable predictions | Noise stable predictions |','|---|---:|---:|---:|---:|---:|']
g=collections.defaultdict(list)
for f in (R/'matched/results').glob('*.json'):
 r=json.loads(f.read_text());g[r['kind'],r['size'],r['mode']].append(r)
for k,n in sorted({(k,n) for k,n,m in g}):
 A,B=[[v for r in g[k,n,m] for v in r['rows']] for m in ('fixed','noise30')]
 def stability(rs):return f'{sum(r["stable"] for r in rs)}/{len(rs)}' if 'stable'in rs[0] else '—'
 md.append(f'| {k} | {n} | {all_(A)} | {all_(B)} | {stability(A)} | {stability(B)} |')
md+=['','The matched QBF bank uses identical quantifier prefix, number of satisfying assignments and equality-constraint types within each true/false pair; the changed dependency is semantic. At 16 variables the three noise policies solve all 16 formulas each. This is evaluating an exponentially expanded truth-value computation tree, not solving compact QBF syntax efficiently.',
'Game tests merge identical positions and read out each legal child value. Optimal moves selected from greedy predicted values; all positions have at least two distinct true move values. Direct variable arity is a clear negative result: the 8-way noise policies got zero correct, whereas both arms succeed when the same operation is encoded as binary folds.',
'Fixed-horizon dataflow uses n rounds without oracle stopping time; final and penultimate vectors must both be correct. Prediction stability alone is insufficient: ordinary policies can converge to an incorrect fixed point. The separate frozen NAND relational closure circuit evaluates a fully supplied Floyd-Warshall computation (see frozen scale study).']
(R/'RESULTS.md').write_text('\n'.join(md)+'\n')
