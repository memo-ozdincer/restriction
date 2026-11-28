"""Offline audit of every archived record using mathematical scalar replay."""
import gzip,json
from collections import defaultdict
from pathlib import Path
from transport import *
P=Path(__file__).resolve().parent/"results"
folders=[P,P/"followup"]+[P/f"branch{t}" for t in (25,75,125)]
total=defaultdict(int);branches={}
for folder in folders:
    panel=json.loads((folder/"panel.json").read_text())["records"]
    obs=[]
    for f in folder.glob("rollouts_*.json.gz"):
        obs.extend(json.loads(gzip.open(f,"rt").read())["rows"])
    assert sorted(r['index'] for r in obs)==list(range(len(panel)))
    g=defaultdict(lambda:[0,0,0,0])
    for r in obs:
        s=panel[r["index"]];root=tuple(tuple(w) for w in s["root"])
        assert s["label"]==r["label"] and s["parent"]==r["parent"]
        if "primitive_witness" in s:
            assert replay_primitive(root,s["primitive_witness"])==s["witness_peak"]
            total["input_primitive_witnesses"]+=1
        if "native_witness" in s:
            assert trivial(replay(root,s["native_witness"])[0])
            total["input_native_witnesses"]+=1
        assert len(r["rows"])==16
        for z in r["rows"]:
            p=root;noops=0
            for t,m in enumerate(z["path"],1):
                q=step(p,m);noops+=q==p;p=q
                if str(t) in z["snapshots"]:assert p==tuple(tuple(w) for w in z["snapshots"][str(t)])
            assert z["success"]==trivial(p)
            assert noops==z["noops"]
            if z["success"]:
                target,proof,peak=replay(root,z["path"])
                assert trivial(target) and len(proof)==z["elementary_witness_len"] and peak==z["max_success_total_len"]
            total["records"]+=1;total["native_moves"]+=len(z["path"]);total["successes"]+=z["success"]
            g[s["label"]][0]+=z["success"];g[s["label"]][1]+=1;g[s["label"]][2]+=len(z["path"])
        g[s["label"]][3]+=any(z["success"] for z in r["rows"])
    print(folder.name,dict(g))
    if folder.name.startswith("branch"):branches[folder.name]=dict(g)
audit=json.loads((P/"suffix_audit_long.json").read_text())["rows"]
for r in audit:
    for a in ("policy","random"):
        path=r[a+"_suffix_long"]
        if path is not None:
            assert len(path)<=12 and len(path)<=150-r["t"]
            p=tuple(tuple(w) for w in r[a+"_state"])
            assert trivial(replay(p,path)[0]);total["suffix_certificates"]+=1
sym=json.loads((P/"symmetry_witness_audit.json").read_text())["rows"]
allpanel=[r for f in folders[:2] for r in json.loads((f/"panel.json").read_text())["records"]]
roots={(r["label"],r["parent"]):r["root"] for r in allpanel if r["label"] not in ("image","matched_image_train")}
for r in sym:
    assert r["neighbor_a"]==r["neighbor_b"]==r["intersection"]
    assert len(r["native_certificate"])<=r["parent_native_steps"]
    assert trivial(replay(tuple(tuple(w) for w in roots[(r["label"],r["parent"])]),r["native_certificate"])[0]);total["symmetry_certificates"]+=1
print("TOTAL verified",dict(total))
