"""Select a paired continuation bank from unmodified public artifacts, verify via atomic permutations."""
import argparse,hashlib,json,re
from pathlib import Path
from collections import Counter
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--artifacts',required=True);p.add_argument('--out',required=True);a=p.parse_args()
root=Path(a.artifacts);out=Path(a.out);out.mkdir(exist_ok=True,parents=True)
files={
'checkpoint_epoch_5019.pt':'1TxNc2eS1r3YuaAbv27s9MFhWvmexhdKm',
'train.json':'18AZXc1dFWHy3iEoSpBqMybOqmxF75nb',
'test.json':'1CuoajnhvCXT5iEstqaKPaR5IeMi4JcC0',
'test_small.json':'12TSeReTnXBSet5XzCD9wSs6mO8Us9i2G',
'vocab.json':'1-ChSYN2b8EjJahxdD6a9LF1NJzV35PdV'}
def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(2**20),b''):h.update(chunk)
    return h.hexdigest()
def tokens(s):return re.findall(r'<[^>]+>',s)
def hop(x):return len(tokens(x['input_text']))-1
train=json.loads((root/'train.json').read_text());test=json.loads((root/'test_small.json').read_text())
atom={}
for r in train:
    h=hop(r)
    if h!=1:continue
    e,k=tokens(r['input_text']);t=tokens(r['target_text'])
    assert t[:-2]==[e,k] and t[-1]=='</a>';atom[e,k]=t[-2]
assert len(atom)==2000
for k in {k for e,k in atom}:assert len({v for (e,r),v in atom.items() if r==k})==200
def verify(rec):
    inp=tokens(rec['input_text']);tar=tokens(rec['target_text']);assert tar[:-2]==inp and tar[-1]=='</a>'
    e=inp[0]
    for k in inp[1:]:e=atom[e,k]
    assert e==tar[-2],rec
eligible=[i for i,r in enumerate(train) if 1<=hop(r)<=12]
assert len(eligible)==167000
# Original train file is ordered by actual hop size, not reliable type labels.
rng=np.random.default_rng(73242);idx=rng.choice(eligible,size=100*32,replace=False)
selected=[train[int(i)] for i in idx]
test=[v for v in test if 2<=hop(v)<=40 and v['type'].endswith('hop_test')]
assert Counter(hop(v) for v in test)=={i:50 for i in range(2,41)}
for rec in (*selected,*test):verify(rec)
assert not ({r['input_text'] for r in selected}&{r['input_text'] for r in test})
# Independent verify entire official 1–12 training pool for exact no-heldout overlap.
eligible_keys=set()
for i in eligible:
    r=train[i];verify(r);eligible_keys.add(r['input_text'])
assert len(eligible_keys)==len(eligible) and not eligible_keys.intersection(r['input_text'] for r in test)
loops=np.clip(np.random.default_rng(74342).poisson(4,size=100),2,8).tolist()
for f,records in [('train_subset.json',selected),('test_subset.json',test)]:
    (out/f).write_text(json.dumps(records,separators=(',',':'))+'\n')
bank=dict(indices=idx.tolist(),loops=loops,eligible_count=len(eligible),selected_hops=dict(Counter(hop(r) for r in selected)),test_hops=dict(Counter(hop(r) for r in test)),
          selection_seed=73242,loop_seed=74342,artifact_files={k:dict(drive_id=v,sha256=sha(root/k),bytes=(root/k).stat().st_size) for k,v in files.items()},
          bank_files={f:dict(sha256=sha(out/f),bytes=(out/f).stat().st_size) for f in ('train_subset.json','test_subset.json')})
(out/'artifacts_manifest.json').write_text(json.dumps(bank,indent=2)+'\n')
print('oracle verified',len(eligible),'official train records and',len(test),'official test records, disjoint; selected',len(selected),'updates',len(loops),flush=True)
