import json
import random
import sys
from collections import Counter
from pathlib import Path

root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'code_orbits'))
from run import COMPAT, WORDS, ALL
case=json.loads((root/'branch_results.json').read_text())[0]
start=case['path'][:10]
arms=[case['path'][-1],max((r['degree'],r['word']) for r in case['legal_next'] if r['isometries'])[1]]
def greedy(prefix, seed):
    rng=random.Random(seed)
    selected=prefix.copy()
    active=ALL
    for x in selected: active &= COMPAT[x]
    while active:
        choices=[]
        bits=active
        while bits:
            low=bits&-bits
            x=low.bit_length()-1
            choices.append(((active&COMPAT[x]).bit_count(),x))
            bits ^= low
        high=max(score for score,x in choices)
        x=rng.choice([x for score,x in choices if score==high])
        selected.append(x)
        active &= COMPAT[x]
    assert all((x^y).bit_count()>=4 for x in selected for y in selected if x!=y)
    return selected
def compare(stem, start, arms):
    rows=[]
    for move in arms:
        rollouts=[greedy(start+[move],seed) for seed in range(128)]
        rows.append(dict(move=move,terminals=dict(Counter(map(len,rollouts))),paths=rollouts))
    (root/stem).write_text(json.dumps(rows,separators=(',',':'))+'\n')
    print(stem,[(r['move'],r['terminals']) for r in rows])

if __name__=='__main__':
    compare('release.json', start, arms)
    witness=json.loads((root/'one.json').read_text())['words']
    prefix=witness[:6]
    control=greedy(prefix,0)[6]
    compare('release_seven.json',prefix,[control,witness[6]])
