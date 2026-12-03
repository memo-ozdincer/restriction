"""Frozen looped GL4 experiment. Distances are opened only after rollout selection."""
from pathlib import Path
from itertools import permutations
import hashlib, json, gzip
import numpy as np

ROOT = Path(__file__).resolve().parent
BANK = ROOT.parent / 'alphacnot_deep_20261203/looped_access/artifacts/ck1600_audit.npz'
bank = np.load(BANK)
states, T = bank['states'], bank['T']
native = np.asarray(bank['logits'][3], dtype='float64')
native -= native.max(1,keepdims=True)
p = np.exp(native)
p /= p.sum(1,keepdims=True)
pack = np.full(65536,-1,int)
pack[states] = np.arange(len(states))
held = pack[bank['holdout']]
cal = np.random.default_rng(17312).choice(np.setdiff1d(np.arange(1,len(states)),held),2048,replace=False)
A = [(i,j) for i in range(4) for j in range(4) if i != j]
eye = sum(1 << (5*i) for i in range(4))
assert states[0] == eye
def apply(m,a):
    i,j = A[a]
    return m ^ (((m >> (4*i)) & 15) << (4*j))
for a in range(12):
    assert np.array_equal(apply(states,a),states[T[:,a]])
perms = list(permutations(range(4)))
frames = [perms[i] for i in [0,*np.random.default_rng(17311).choice(np.arange(1,24),7,replace=False)]]
mat = ((states[:,None] >> np.arange(16)) & 1).reshape(-1,4,4)
probs = []
for perm in frames:
    q = np.array(perm)
    f = pack[(mat[:,q][:,:,q].reshape(-1,16) * (1 << np.arange(16))).sum(1)]
    a = [A.index((perm.index(i),perm.index(j))) for i,j in A]
    for k in range(12):
        assert np.array_equal(f[T[:,k]],T[f,a[k]])
    probs.append(p[f][:,a])
probs = np.asarray(probs)
gates = probs.argmax(2)
vote = probs.mean(0).argmax(1)
top = np.sort(p,axis=1)
margin = top[:,-1] - top[:,-2]
def greedy(r,act):
    s = r.copy()
    seq = np.full((len(r),16),-1,int)
    for t in range(16):
        live = s != 0
        a = act[s[live]]
        seq[live,t] = a
        s[live] = T[s[live],a]
    count = (seq != -1).sum(1)
    length = np.where(s==0,count,17)
    return length,seq,count
def depart(x):
    return np.where(margin<x,vote,gates[0])
thresholds = [0,.1,.25,.5,.75,1]
scores = [float(greedy(cal,depart(x))[0].mean()) for x in thresholds]
chosen = thresholds[int(np.argmin(scores))]
runs = {}
def record(name,res,multiplier=1):
    length,path,count = res
    runs[name] = length,path,count*multiplier
record('native',greedy(held,gates[0]))
record('learned',greedy(held,depart(chosen)),8)
record('vote',greedy(held,vote),8)
portfolio = [greedy(held,a) for a in gates]
lens,paths,calls = map(np.stack,zip(*portfolio))
best = lens.argmin(0)
idx = np.arange(len(held))
record('portfolio',(lens[best,idx],paths[best,idx],calls.sum(0)))
def beam(root):
    frontier = [(0.,int(root),())]
    visited = {int(root)}
    queries = 0
    for t in range(16):
        pool = {}
        for score,s,path in frontier:
            queries += 1
            for a,ss in enumerate(T[s]):
                if ss in visited:
                    continue
                score2 = score + np.log(p[s,a])
                if ss not in pool or score2>pool[ss][0]:
                    pool[ss] = (score2,ss,path+(a,))
        if 0 in pool:
            return pool[0][2],queries
        frontier = sorted(pool.values(),key=lambda v:-v[0])[:8]
        visited.update(s for _,s,_ in frontier)
    return (),queries
bs = [beam(r) for r in held]
record('beam',(np.array([len(a) if a else 17 for a,_ in bs]),np.array([list(a)+[-1]*(16-len(a)) for a,_ in bs]),np.array([n for _,n in bs])))
# Independent scoring and packed-state witness verification.
d = bank['d'][held]
out = []
rows = []
for j,r in enumerate(held):
    row = dict(root=int(states[r]),optimum=int(d[j]))
    for name,(length,paths,calls) in runs.items():
        path = [int(a) for a in paths[j] if a>=0]
        m = int(states[r])
        for a in path:
            m = apply(m,a)
        assert (m==eye) == (length[j]<=16)
        assert m!=eye or len(path)==length[j]>=d[j]
        row[name] = dict(path=path,queries=int(calls[j]),capped=int(length[j]))
    rows.append(row)
for name,(length,_,cost) in runs.items():
    out.append(dict(method=name,optimal=int((length==d).sum()),solved=int((length<17).sum()),mean_capped=float(length.mean()),queries=int(cost.sum()),learned_shorter=int((runs['learned'][0]<length).sum()),learned_longer=int((runs['learned'][0]>length).sum())))
summary = dict(panel=len(held),frames=frames,calibration_indices=cal.tolist(),thresholds=thresholds,mean_calibration_lengths=scores,chosen=chosen,archive_sha256=hashlib.sha256(BANK.read_bytes()).hexdigest(),results=out)
(ROOT/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
with gzip.open(ROOT/'rollouts.jsonl.gz','wt') as f:
    for row in rows:
        f.write(json.dumps(row)+'\n')
print(chosen,scores,out)
