"""Recompute the registered availability decision from retrieved per-board arrays."""
from collections import Counter
import json
from pathlib import Path

import numpy as np

root = Path(__file__).resolve().parent
cfg = json.loads((root / "config.json").read_text())
scores = json.loads((root / "scores.json").read_text())
assert len(scores) == len(cfg["eligible_modes"])*len(cfg["development_seeds"])*len(cfg["ages"])
assert {r["seed"] for r in scores} == set(cfg["development_seeds"])
assert len({(r["seed"],r["mode"],r["age"]) for r in scores}) == len(scores)
records, work, classifications = [], Counter(), Counter()
for r in scores:
    stem = f'{r["mode"]}-{r["seed"]}-{r["age"]}'
    contrasts = []
    with np.load(root / "raw" / (stem + ".npz")) as raw:
        for arm in ("source","carry","reset_m"):
            for bank in ("long1","long2","short"):
                vals = raw[f"{arm}_{bank}"]
                assert np.isfinite(vals).all() and ((vals>=0)&(vals<=1)).all()
                assert np.allclose(vals[:,0]*vals[:,1],vals[:,2],atol=1e-14,rtol=0)
                np.testing.assert_allclose(vals.mean(axis=0),r["scores"][arm][bank],atol=1e-12)
        for bank in ("long1","long2","short"):
            contrasts.append((100*(raw[f"carry_{bank}"]-raw[f"reset_m_{bank}"]).mean(axis=0)).tolist())
    hist = json.loads((root/"raw"/(stem+".json")).read_text())
    for arm, updates in hist.items():
        assert len(updates) == cfg["future_steps"]
        for u in updates:
            for field in ["wins","attempts","mixed","active_ticks","padded_ticks","primitive_moves"]:
                work[field] += u[field]
            work["updates"] += 1
            work["nonzero_gradient_updates"] += int(u["gradient_norm"]>0)
    threshold = cfg["crossover_min_pp"]
    def direction(d):
        return int(d[0] > threshold and d[1] < -threshold) - int(d[1] > threshold and d[0] < -threshold)
    orientation = [direction(d) for d in contrasts[:2]]
    is_material = orientation[0] != 0 and orientation[0] == orientation[1]
    first = all(d[0] > threshold for d in contrasts[:2]) or all(d[0] < -threshold for d in contrasts[:2])
    second = all(d[1] > threshold for d in contrasts[:2]) or all(d[1] < -threshold for d in contrasts[:2])
    category = "opposite" if is_material else "both_same" if first and second else "only_junction1" if first else "only_junction2" if second else "neither"
    classifications[category] += 1
    first_to_second = min(min(d[0], -d[1]) for d in contrasts[:2])
    second_to_first = min(min(d[1], -d[0]) for d in contrasts[:2])
    records.append(dict(seed=r["seed"],mode=r["mode"],age=r["age"],delta_pp=contrasts,
                        material=is_material,category=category,
                        crossover_strength_pp=max(first_to_second, second_to_first)))

passed = [r for r in records if r["material"]]
counts = [len(passed),len({r["seed"] for r in passed}),len({r["mode"] for r in passed})]
gate = all(v >= m for v,m in zip(counts,[cfg["min_material_pairs"],cfg["min_independent_seeds"],cfg["min_distinct_modes"]]))
out=dict(gate="PASS" if gate else "FAIL",eligible=len(records), material=counts[0],
         material_seeds=counts[1], material_modes=counts[2],classifications=dict(classifications),
         work=dict(work),records=records)
(root/"summary.json").write_text(json.dumps(out,indent=2)+"\n")
print(json.dumps({k:v for k,v in out.items() if k!="records"},indent=2))
for r in sorted(records,key=lambda x:x["crossover_strength_pp"],reverse=True)[:4]:
    print(r["mode"],r["seed"],r["age"],np.round(r["delta_pp"],2).tolist())
