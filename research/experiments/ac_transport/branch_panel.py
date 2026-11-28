import json
from pathlib import Path
p=Path('/tmp/ac-transport-full')
src=json.loads((p/'panel.json').read_text())['records']
audit=json.loads((p/'suffix_audit_long.json').read_text())['rows']
for t in (25,75,125):
    records=[]
    for i,r in enumerate(audit):
        if r['t']!=t:continue
        # Use pair index as RNG namespace. Both arms share key and horizon.
        records.extend([dict(label="branch",root=r['policy_state'],parent=i,source_index=r['index'],source_rollout=r['rollout'],depth=t),
                        dict(label="restart",root=src[r['index']]['root'],parent=i,source_index=r['index'],source_rollout=r['rollout'],depth=t)])
    out=p/f"branch{t}";out.mkdir(exist_ok=True)
    (out/'panel.json').write_text(json.dumps(dict(seed=20261128,records=records),separators=(',',':')))
    print(t,len(records),'roots')
