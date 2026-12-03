"""Read a frozen recurrent query by applying independently drawn test operations."""
from pathlib import Path
import gzip
import hashlib
import json
import platform
import subprocess
import sys
import time

import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "latent_block_schedule_20261202"
sys.path.insert(0, str(SOURCE))
import base_audit as layer
import audit as archived

N = 192
CHECKS = 24
SEED = 12031253
MODES = ("native", "decoded", "true", "decoded_norm")


def step(w, q, rows):
    return layer.block(w, q, np.concatenate((q, rows), axis=1))


def decode(w, query):
    return layer.linear(w, layer.norm(w, query[:, 0], "final"), "out").argmax(axis=-1)


def encode_key(w, key):
    x = np.zeros((len(key), 1, 33), dtype=np.float32)
    x[np.arange(len(key)), 0, key] = 1
    x[:, 0, -1] = 1
    return layer.linear(w, x, "enc")


def run_bank(n, prefix, single_cycle):
    x, _, _, rng = layer.gen(SEED+n, n, N, single_cycle)
    truth_path = layer.oracle(x, prefix)
    keys = x[:, 1:, :16].argmax(2)
    new_tables = np.broadcast_to(x[:, 1:], (CHECKS, *x[:, 1:].shape)).copy()
    inverse = np.full((CHECKS, N, 16), -1, dtype=np.int16)
    for j in range(CHECKS):
        for i in range(N):
            vals = rng.permutation(keys[i])
            new_tables[j, i, :, 16:32] = np.eye(16)[vals]
            inverse[j, i, vals] = keys[i]
            assert np.array_equal(inverse[j,i,new_tables[j,i,:,16:32].argmax(1)], keys[i])
    data = dict(keys=keys.tolist(), mapping=x[:,1:,16:32].argmax(2).tolist(),
                start=x[:,0,:16].argmax(1).tolist(), truth_path=truth_path.tolist(),
                continuations=new_tables[:,:,:,16:32].argmax(3).tolist(), runs={})
    for f in sorted((SOURCE/"trajectory/results/pointer").glob("*.pt")):
        weights = layer.load_pt(f)["t600"]
        expected = json.loads(f.with_suffix(".json").read_text())["hashes"]["t600"]
        assert layer.digest(weights) == expected
        q = layer.linear(weights, x[:,:1], "enc")
        rows = layer.linear(weights, x[:,1:], "enc")
        trajectory = []
        for _ in range(prefix):
            q = step(weights, q, rows)
            trajectory.append(decode(weights, q))
        oracle_replay = archived.forward(weights, x, prefix, "rotate0").argmax(2)
        assert np.array_equal(np.stack(trajectory, axis=1), oracle_replay)
        dec = trajectory[-1]
        true = truth_path[:,-1]
        q_dec = encode_key(weights, dec)
        q_truth = encode_key(weights, true)
        norm = np.linalg.norm(q, axis=-1, keepdims=True) / np.linalg.norm(q_dec, axis=-1, keepdims=True)
        states=(q,q_dec,q_truth,q_dec*norm)
        votes=np.empty((4,N,CHECKS), dtype=np.int16)
        predictions=np.empty_like(votes)
        for j in range(CHECKS):
            new_rows = layer.linear(weights, new_tables[j], "enc")
            for k, operand in enumerate(states):
                p = decode(weights, step(weights, operand, new_rows))
                predictions[k,:,j]=p
                votes[k,:,j]=inverse[j,np.arange(N),p]
        runs = {}
        for mode, op, answers in zip(MODES,votes,predictions):
            stats=[]
            for i,row in enumerate(op):
                valid = row[:12][row[:12]>=0]
                counts = np.bincount(valid,minlength=16)
                c=int(counts.argmax()) if len(valid) else -1
                first=int(counts.max())
                second=int((row[12:]==c).sum()) if c>=0 else 0
                stats.append(dict(candidate=c,identification=first,confirmation=second,strong=min(first,second)>=10))
            runs[mode]=dict(stats=stats,answers=answers.tolist(),inverse_votes=op.tolist())
        data["runs"][f.stem]=dict(weight_sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
                                   decoded=dec.tolist(),trajectory=oracle_replay.tolist(),runs=runs)
    return data


def summarize(data):
    truth=np.asarray(data['truth_path'])[:,-1]
    result={}
    for model,x in data['runs'].items():
        dec=np.array(x['decoded'])
        by_mode={}
        for mode,v in x['runs'].items():
            st=v['stats']
            c=np.array([i['candidate'] for i in st])
            strong=np.array([i['strong'] for i in st])
            get=lambda mask:int(np.asarray(mask).sum())
            by_mode[mode]=dict(stable=get(strong),as_decoder=get(strong & (c==dec)),
                  correct_latent_wrong_decode=get(strong & (c==truth) & (dec!=truth)),
                  wrong_latent_correct_decode=get(strong & (c!=truth) & (dec==truth)),
                  both_wrong_different=get(strong & (c!=truth) & (dec!=truth) & (c!=dec)),
                  confirmation_answer_accuracy=float(np.mean(np.asarray(v['inverse_votes'])[:,12:]==truth[:,None])))
        result[model]=dict(decoded_correct=int((dec==truth).sum()),modes=by_mode)
    return result


def main():
    start=time.monotonic()
    banks={"native":run_bank(8,3,False),"transfer":run_bank(16,7,True)}
    raw=json.dumps(banks,separators=(',',':')).encode()
    with gzip.GzipFile(HERE/'traces.json.gz',mode='wb',mtime=0) as f:
        f.write(raw)
    result=dict(banks={k:summarize(d) for k,d in banks.items()},seconds=time.monotonic()-start,
                host=platform.machine(),numpy=np.__version__,python=sys.version,
                git=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
                dirty=True,seed=SEED,queries_per_bank=N,checks=CHECKS,
                evidence_sha256=hashlib.sha256(raw).hexdigest(),plan_sha256=hashlib.sha256((HERE/'PLAN.md').read_bytes()).hexdigest())
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    main()
