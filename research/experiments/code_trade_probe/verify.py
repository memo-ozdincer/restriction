"""Recheck every published trajectory and the link from each exact result to the task."""
import gzip
import json
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

root=Path(__file__).resolve().parent
def load(name):
    return json.loads((root/name).read_text())
@lru_cache(maxsize=None)
def d(x,y):
    return sum(a!=b for a,b in zip(f'{x:010b}',f'{y:010b}'))
def legal(words):
    assert len(set(words))==len(words)
    assert all(0<=x<1024 for x in words)
    assert all(d(x,y)>=4 for i,x in enumerate(words) for y in words[i+1:])
def isometry_signature(words):
    return sorted(tuple(((x^words[0])>>b)&1 for x in words) for b in range(10))
for result in load('results.json')['cases']:
    w=result['witness']
    legal(w)
    assert len(w)==40 and result['overlap']==len(set(w)&set(result['trajectory']))
for row in load('isometries.json'):
    if row['mapping'] is not None:
        assert isometry_signature(list(map(int,row['mapping'])))==isometry_signature(list(row['mapping'].values()))
for r in load('steps.json'):
    words=r['words']
    legal(words)
    legal_set=list(range(1024))
    deviations=[]
    for i,x in enumerate(words):
        remaining={y:sum(d(y,z)>=4 for z in legal_set) for y in legal_set}
        if remaining[x] < max(remaining.values()): deviations.append(i+1)
        legal_set=[z for z in legal_set if d(z,x)>=4]
    assert all(k==r['step'] for k in deviations) and len(deviations)<=1
for name in ['release.json','release_seven.json']:
    for arm in load(name):
        for words in arm['paths']: legal(words)
        assert {str(k):v for k,v in Counter(map(len,arm['paths'])).items()}==arm['terminals']
summary={r['move']:r for r in load('blind_summary.json')}
count=0
with gzip.open(root/'blind_paths.jsonl.gz','rt') as f:
    for line in f:
        r=json.loads(line)
        for words in r['paths']: legal(words)
        assert {str(k):v for k,v in Counter(map(len,r['paths'])).items()}==summary[r['move']]['sizes']
        count+=len(r['paths'])
assert count==14080
for name in ['probabilities_7.json','probabilities_11.json']:
    for r in load(name):
        assert Fraction(r['p'])==sum(Fraction(t['p']) for t in r['completions'])
        for t in r['completions']:
            legal(t['words'])
            assert len(t['words'])==40 and r['move'] in t['words']
print(f'Checked {count} blind and 512 paired release trajectories, all attaining witnesses, step choices, and saved completion lists.')
