"""Audit exact seventh-step quartile probabilities and the adaptive comparator."""
from collections import defaultdict
from fractions import Fraction
import gzip
import itertools
import json
from pathlib import Path

p=Path('../code_trade_probe')
groups=defaultdict(list)
for row in json.loads((p/'blind_exact.json').read_text())['rows']:
    groups[row['degree']].append(Fraction(row['p']))
assert sum(map(len,groups.values()))==440
exact=[]
for start in range(0,440,110):
    pos=0
    total=Fraction()
    for degree,probs in sorted(groups.items(),reverse=True):
        n=max(0,min(start+110,pos+len(probs))-max(start,pos))
        total+=Fraction(n,len(probs))*sum(probs)
        pos+=len(probs)
    exact.append(str(total/110))
def read(k,s):
    path=Path(f'ts-{k}{s}.txt')
    gz=path.with_suffix('.txt.gz')
    if path.exists():
        gz.write_bytes(gzip.compress(path.read_bytes(),mtime=0));path.unlink()
    with gzip.open(gz,'rt') as f: return [list(map(int,l.split())) for l in f]
rows=[]
for seed in range(3):
    train,test=read('train',seed),read('test',seed)
    count=[0]*160
    hits=[0]*160
    assert len(train)==10240 and len(test)==2048
    for i,a,s,n,c in train:
        count[a]+=1;hits[a]+=n==40
    arm=max(range(160),key=lambda a:Fraction(1+hits[a],2+count[a]))
    assert all(row[1]==arm for row in test)
    assert all(all((a^b).bit_count()>=4 for a,b in itertools.combinations(row[4:],2)) for row in test)
    rows.append(dict(seed=seed,arm=[arm//4+1,arm%4],train_hits=sum(hits),test_hits=sum(len(row)==44 for row in test),train_scores=sum(row[4] for row in train),test_scores=sum(row[3] for row in test)))
result=dict(exact_quartile7=exact,thompson=rows)
Path('rivals.json').write_text(json.dumps(result,indent=1)+'\n')
